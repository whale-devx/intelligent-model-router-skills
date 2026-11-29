import unittest

from unittest.mock import patch

from tools import evaluate_heldout_text as evaluator
from tools.evaluate_heldout_text import observed_cost


class ObservedCostTests(unittest.TestCase):
    def test_charge_includes_rejected_and_failed_calls(self):
        cohort = [{"billed_usd_micros": n} for n in (0, 8, 13)]
        result = observed_cost(cohort, accepted=2)
        self.assertEqual(result["total_usd_micros"], 21)
        self.assertEqual(result["usd_micros_per_accepted"], 10.5)
        self.assertIsNone(observed_cost(cohort, accepted=0)["usd_micros_per_accepted"])

    def test_partial_cost_is_unknown_and_measured_zero_is_valid(self):
        measured = {"billed_usd_micros": 0}
        result = observed_cost([measured, {"billed_usd_micros": None}, {}], accepted=1)
        self.assertEqual(result["attempts_with_charge"], 1)
        self.assertIsNone(result["total_usd_micros"])
        self.assertIsNone(result["usd_micros_per_accepted"])
        self.assertEqual(observed_cost([measured], accepted=1)["usd_micros_per_accepted"], 0)

    def test_invalid_charge_is_rejected(self):
        for value in (-1, True, 1.5, "1"):
            with self.subTest(value=value), self.assertRaises(ValueError):
                observed_cost([{"billed_usd_micros": value}], accepted=1)

    def test_router_replay_charges_selected_attempt_even_if_answer_is_rejected(self):
        original_load = evaluator.load

        def fixture(path):
            data = original_load(path)
            if path.endswith("observations.json"):
                for row in data:
                    if row["model"] == "gpt-6.2-sol":
                        row["billed_usd_micros"] = 10
                        if row["task"] == "amend" and row["trial"] == 1:
                            row["answer"] = "incorrect"
            return data

        with patch.object(evaluator, "load", side_effect=fixture):
            report = evaluator.evaluate(costs=True)
        self.assertEqual(report["router"], report["gpt-6.2-sol"])
        self.assertEqual(report["router"]["accepted"], 5)
        self.assertEqual(report["router"]["usd_micros_per_accepted"], 12)
        self.assertIsNone(report["gpt-6.2-astra"]["total_usd_micros"])
