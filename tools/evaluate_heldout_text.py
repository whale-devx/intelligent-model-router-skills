"""Score the preregistered recommendation and fixed baselines on matched observations."""
import json
import math
from pathlib import Path
import statistics
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]


def load(path):
    return json.loads((ROOT / path).read_bytes())


def evaluate():
    plan = load("tests/fixtures/evidence-backed-text.json")
    decisions = load("docs/heldout-text-decisions.json")
    rows = load("docs/heldout-text-observations.json")
    tasks = {task["id"]: task["expected"] for task in plan["tasks"]}
    models = [m["id"] for m in plan["router_request"]["models"]]
    expected = {(task, model, trial) for task in tasks for model in models for trial in (1, 2)}
    keys = {(r["task"], r["model"], r["trial"]) for r in rows}
    if keys != expected or len(rows) != len(expected):
        raise ValueError("Missing, repeated, or unexpected run in matched cohort")

    by_task = {d["task"]: d for d in decisions}
    if len(decisions) != len(tasks) or set(by_task) != set(tasks):
        raise ValueError("Expected one frozen decision per task")
    result = subprocess.run([sys.executable, str(ROOT / "skills/intelligent-model-router/scripts/route.py"),
                             "--input", "-", "--as-of", "2026-11-30"],
                            input=json.dumps(plan["router_request"]), text=True, capture_output=True, check=True)
    selected = json.loads(result.stdout)["selected"]["id"]
    if any(d["selected"] != selected for d in decisions):
        raise ValueError("Actual CLI no longer reproduces the frozen decisions")

    summaries = {}
    for strategy in ["router", *models]:
        cohort = [r for r in rows if r["model"] == (
            by_task[r["task"]]["selected"] if strategy == "router" else strategy)]
        accepted = sum(r["exit_code"] == 0 and isinstance(r["answer"], str)
                       and r["answer"].strip() == tasks[r["task"]] and not r["operations"] for r in cohort)
        times = sorted(r["elapsed_seconds"] + (by_task[r["task"]]["elapsed_seconds"]
                       if strategy == "router" else 0) for r in cohort)
        summaries[strategy] = {"accepted": accepted, "runs": len(cohort),
                               "process_failures": sum(r["exit_code"] != 0 for r in cohort),
                               "tool_policy_violations": sum(bool(r["operations"]) for r in cohort),
                               "median_seconds": round(statistics.median(times), 3),
                               "p95_seconds": round(times[math.ceil(.95 * len(times)) - 1], 3)}
    return summaries


if __name__ == "__main__":
    print(json.dumps(evaluate(), indent=2))
