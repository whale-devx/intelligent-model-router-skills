"""Record explicit operator feedback on completed model attempts in a local database."""
import argparse
import json
from pathlib import Path
import re
import sqlite3


def identifier(value):
    if not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9._:/@+-]{0,199}", value):
        raise argparse.ArgumentTypeError("use a short identifier without whitespace")
    return value


def record(db, attempt, model, outcome):
    db.execute("""CREATE TABLE IF NOT EXISTS routing_feedback (
        attempt TEXT PRIMARY KEY, model TEXT NOT NULL, outcome TEXT NOT NULL
        CHECK(outcome IN ('accepted', 'rejected'))
    )""")
    with db:
        db.execute("INSERT INTO routing_feedback VALUES (?, ?, ?) ON CONFLICT(attempt) DO NOTHING",
                   (attempt, model, outcome))
        stored = db.execute("SELECT model, outcome FROM routing_feedback WHERE attempt = ?",
                            (attempt,)).fetchone()
        if stored != (model, outcome):
            raise ValueError("attempt already has different feedback")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--db", required=True, type=Path, help="operator-selected local SQLite file")
    actions = parser.add_subparsers(dest="action", required=True)
    add = actions.add_parser("record")
    add.add_argument("--attempt", type=identifier, required=True)
    add.add_argument("--model", type=identifier, required=True)
    add.add_argument("--outcome", choices=("accepted", "rejected"), required=True)
    actions.add_parser("summary")
    args = parser.parse_args()
    try:
        path = args.db.resolve().as_uri()
        mode = "ro" if args.action == "summary" else "rwc"
        db = sqlite3.connect(path + "?mode=" + mode, uri=True)
        try:
            if args.action == "record":
                record(db, args.attempt, args.model, args.outcome)
                result = {"attempt": args.attempt, "outcome": args.outcome}
            else:
                rows = db.execute("""SELECT model, count(*), sum(outcome = 'accepted')
                                     FROM routing_feedback GROUP BY model ORDER BY model""")
                result = [{"model": model, "attempts": count, "accepted": accepted,
                           "rejected": count - accepted} for model, count, accepted in rows]
        finally:
            db.close()
    except (OSError, ValueError, sqlite3.Error) as exc:
        parser.exit(2, f"feedback: {exc}\n")
    print(json.dumps(result))


if __name__ == "__main__":
    main()
