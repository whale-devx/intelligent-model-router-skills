"""Replay the pinned cold-start router trial and score the observed fixed-model runs."""
import json
import math
from pathlib import Path
import subprocess
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
AS_OF = "2026-11-30"


def evaluate():
    plan = json.loads((ROOT / "tests/fixtures/cold-start-tasks.json").read_bytes())
    observations = json.loads((ROOT / "docs/cold-start-observations.json").read_bytes())
    tasks = {task["id"]: task for task in plan["tasks"]}
    expected = {(task, model) for task in tasks for model in plan["models"]}
    observed = {(row["task"], row["model"]) for row in observations}
    if len(observations) != len(expected) or observed != expected:
        raise ValueError("Expected exactly one observed run per task and fixed model")

    models = [{"id": model, "api_model_id": model, "model_key": f"codex/{model}@cli-default",
               "provider": "codex", "access": "verified", "observed_at": AS_OF,
               "access_source": "observed Codex CLI text sessions", "capabilities": ["text"],
               "actions": ["recommend"], "local": False} for model in plan["models"]]
    request = {"schema_version": "1.0", "host": {"id": "codex-cli", "actions": ["recommend"]},
               "task": {"kind": "text", "language": "en", "intent": "recommend", "risk": "low",
                        "required_capabilities": ["text"]}, "policy": {"mode": plan["policy"]},
               "models": models, "evidence": plan["evidence"]}
    decisions = []
    for task_id in tasks:
        start = time.perf_counter()
        proc = subprocess.run([sys.executable, str(ROOT / "skills/intelligent-model-router/scripts/route.py"),
                               "--input", "-", "--as-of", AS_OF], input=json.dumps(request),
                              text=True, capture_output=True, check=False)
        latency = round(time.perf_counter() - start, 3)
        decision = json.loads(proc.stdout)
        if (proc.returncode != 2 or decision["status"] != "insufficient_evidence"
                or decision["selected"] is not None or decision["excluded"]):
            raise ValueError(f"Unexpected cold-start decision for {task_id}: {decision}")
        decisions.append({"task": task_id, "status": decision["status"], "router_seconds": latency})

    fixed = {}
    for model in plan["models"]:
        rows = [r for r in observations if r["model"] == model]
        times = sorted(r["elapsed_seconds"] for r in rows)
        accepted = sum(r["exit_code"] == 0 and isinstance(r["answer"], str)
                       and r["answer"].strip() == tasks[r["task"]]["expected"]
                       and not r["operations"] for r in rows)
        fixed[model] = {"accepted": accepted, "attempts": len(rows),
                        "process_failures": sum(r["exit_code"] != 0 for r in rows),
                        "tool_policy_violations": sum(bool(r["operations"]) for r in rows),
                        "p95_seconds_nearest_rank": times[math.ceil(.95 * len(times)) - 1]}
    return {"abstentions": len(decisions), "decisions": decisions, "fixed_baselines": fixed}


if __name__ == "__main__":
    print(json.dumps(evaluate(), indent=2))
