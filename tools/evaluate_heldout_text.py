"""Score the preregistered recommendation and fixed baselines on matched observations."""
import argparse
import itertools
import json
import math
from pathlib import Path
import statistics
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]


def load(path):
    return json.loads((ROOT / path).read_bytes())


def paired_latency(left, right):
    """Compare matching task and repetition, keeping each task together on omission."""
    if left.keys() != right.keys() or not left:
        raise ValueError("Expected matching, nonempty task/trial timings")
    tasks = sorted({task for task, _ in left})
    if len(tasks) < 2:
        raise ValueError("Sensitivity requires at least two distinct tasks")
    # Recorded values have millisecond resolution. Compare integer milliseconds
    # so equal recorded latencies remain ties after adding routing overhead.
    deltas = {key: round(left[key] * 1000) - round(right[key] * 1000) for key in left}
    return {
        "matched_runs": len(deltas),
        "faster": sum(delta < 0 for delta in deltas.values()),
        "tied": sum(delta == 0 for delta in deltas.values()),
        "slower": sum(delta > 0 for delta in deltas.values()),
        "median_paired_delta_ms": statistics.median(deltas.values()),
        "median_delta_ms_after_omitting_task": {
            task: statistics.median([delta for (other, _), delta in deltas.items() if other != task])
            for task in tasks
        },
    }


def observed_cost(cohort, accepted):
    """Report observed inference charges, including failed and rejected attempts."""
    charges = [row["billed_usd_micros"] for row in cohort if row.get("billed_usd_micros") is not None]
    if any(type(charge) is not int or charge < 0 for charge in charges):
        raise ValueError("billed_usd_micros must be a nonnegative integer or null")
    total = sum(charges) if len(charges) == len(cohort) and cohort else None
    return {"attempts": len(cohort), "accepted": accepted, "attempts_with_charge": len(charges),
            "total_usd_micros": total,
            "usd_micros_per_accepted": total / accepted if total is not None and accepted else None}


def task_acceptance(cohort, tasks):
    """Count a task as consistently accepted only if every recorded trial passed."""
    outcomes = {task: [] for task in tasks}
    for row in cohort:
        task = row["task"]
        passed = (row["exit_code"] == 0 and isinstance(row["answer"], str)
                  and row["answer"].strip() == tasks[task] and not row["operations"])
        outcomes[task].append(passed)
    if not outcomes or not all(outcomes.values()):
        raise ValueError("Expected observations for every task")
    counts = {task: {"accepted": sum(results), "attempts": len(results)}
              for task, results in outcomes.items()}
    accepted = sum(row["accepted"] for row in counts.values())
    consistent = sum(all(results) for results in outcomes.values())
    return {"by_task": counts, "accepted_attempts": accepted, "attempts": len(cohort),
            "accepted_attempt_rate": accepted / len(cohort),
            "all_trials_accepted_tasks": consistent, "tasks": len(outcomes),
            "all_trials_accepted_task_rate": consistent / len(outcomes)}


def evaluate(paired=False, costs=False, acceptance=False):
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
    timings = {}
    cost_summaries = {}
    for strategy in ["router", *models]:
        cohort = [r for r in rows if r["model"] == (
            by_task[r["task"]]["selected"] if strategy == "router" else strategy)]
        acceptance_report = task_acceptance(cohort, tasks)
        if acceptance:
            summaries[strategy] = acceptance_report
            continue
        accepted = acceptance_report["accepted_attempts"]
        if costs:
            cost_summaries[strategy] = observed_cost(cohort, accepted)
            continue
        timings[strategy] = {
            (r["task"], r["trial"]): r["elapsed_seconds"] + (
                by_task[r["task"]]["elapsed_seconds"] if strategy == "router" else 0)
            for r in cohort
        }
        times = sorted(timings[strategy].values())
        summaries[strategy] = {"accepted": accepted, "runs": len(cohort),
                               "process_failures": sum(r["exit_code"] != 0 for r in cohort),
                               "tool_policy_violations": sum(bool(r["operations"]) for r in cohort),
                               "median_seconds": round(statistics.median(times), 3),
                               "p95_seconds": round(times[math.ceil(.95 * len(times)) - 1], 3)}
    if costs:
        return cost_summaries
    if paired:
        return {f"{left} minus {right}": paired_latency(timings[left], timings[right])
                for left, right in itertools.combinations(timings, 2)}
    return summaries


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--costs", action="store_true", help="report observed inference charges and coverage")
    mode.add_argument("--paired-latency", action="store_true",
                        help="compare matched latency differences and leave one task out at a time")
    mode.add_argument("--acceptance", action="store_true",
                      help="report exact-match acceptance by attempt and across all repetitions of each task")
    args = parser.parse_args()
    print(json.dumps(evaluate(args.paired_latency, args.costs, args.acceptance), indent=2))
