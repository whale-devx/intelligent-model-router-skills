"""Compare complete-cohort abstention with worst-case pair-score bounds on a fixed synthetic grid."""
import itertools
import json
from pathlib import Path
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]
SKILL = ROOT / "skills/intelligent-model-router"
MODELS = range(3)
ORIGINS = range(2)


def unique_winner(lower, upper):
    for model in MODELS:
        if all(lower[model] > upper[other] for other in MODELS if other != model):
            return model
    return None


def bounds(values, mask):
    lower = [0] * len(MODELS)
    upper = [0] * len(MODELS)
    for origin in ORIGINS:
        for left, right in itertools.combinations(MODELS, 2):
            if all(mask & (1 << (origin * len(MODELS) + model)) for model in (left, right)):
                winner = left if values[origin][left] > values[origin][right] else right
                lower[winner] += 1
                upper[winner] += 1
            else:
                upper[left] += 1
                upper[right] += 1
    return lower, upper


def cli_check():
    request = json.loads((SKILL / "assets/example-request.json").read_bytes())
    request["policy"]["mode"] = "quality"
    origins = sorted({row["origin_id"] for row in request["evidence"]})
    keys = [m["model_key"] for m in request["models"]]
    for row in request["evidence"]:
        row["value"] = 3 - keys.index(row["model_key"])

    def run():
        proc = subprocess.run(
            [sys.executable, str(SKILL / "scripts/route.py"), "--input", "-", "--as-of", "2026-11-20"],
            input=json.dumps(request), capture_output=True, text=True,
        )
        result = json.loads(proc.stdout)
        return proc.returncode, result

    code, full = run()
    if code != 0 or full["selected"]["model_key"] != keys[0] or len(full["rankings"]) != 3:
        raise RuntimeError("full fixture did not rank the three expected eligible endpoints")
    request["evidence"] = [r for r in request["evidence"] if
                           (r["origin_id"], r["model_key"]) != (origins[1], keys[2])]
    code, partial = run()
    if code != 2 or partial["status"] != "insufficient_evidence":
        raise RuntimeError("partial fixture did not abstain")
    return {"complete": full["status"], "partial": partial["status"],
            "partial_coverage": partial["evidence_coverage"]}


def main():
    orders = list(itertools.permutations(MODELS))
    full_mask = (1 << (len(MODELS) * len(ORIGINS))) - 1
    partial_cases = partial_selected = unique_full = unique_partial_truth = 0
    for values in itertools.product(orders, repeat=len(ORIGINS)):
        full_scores = [sum(order[model] for order in values) for model in MODELS]
        truth = unique_winner(full_scores, full_scores)
        unique_full += truth is not None
        if bounds(values, full_mask) != (full_scores, full_scores):
            raise AssertionError("full observations changed the pair scores")
        for mask in range(full_mask):
            low, high = bounds(values, mask)
            if not all(low[i] <= full_scores[i] <= high[i] for i in MODELS):
                raise AssertionError("completed score outside its bounds")
            selected = unique_winner(low, high)
            partial_cases += 1
            unique_partial_truth += truth is not None
            if selected is not None:
                partial_selected += 1
                if selected != truth:
                    raise AssertionError("strict interval winner disagreed with the completed scores")
    print(json.dumps({"complete_orders": len(orders) ** len(ORIGINS),
                      "complete_orders_with_unique_winner": unique_full,
                      "partial_cases": partial_cases, "partial_cases_with_unique_full_winner": unique_partial_truth,
                      "partial_unique_winner_certificates": partial_selected,
                      "partial_abstentions": partial_cases - partial_selected, "cli": cli_check()}, indent=2))


if __name__ == "__main__":
    main()
