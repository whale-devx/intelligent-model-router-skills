import unittest

from tools.evaluate_heldout_text import task_acceptance


class TaskAcceptanceTests(unittest.TestCase):
    def test_failures_count_against_the_task_and_attempt(self):
        tasks = {"a": "yes", "b": "no", "c": "ok"}
        rows = [{"task": task, "answer": answer, "exit_code": 0, "operations": []}
                for task, answer in tasks.items() for _ in range(2)]
        rows[1]["operations"] = ["read"]
        rows[2]["exit_code"] = 1
        rows[3]["answer"] = "wrong"
        report = task_acceptance(rows, tasks)
        self.assertEqual(report["by_task"]["a"], {"accepted": 1, "attempts": 2})
        self.assertEqual(report["accepted_attempt_rate"], 3 / 6)
        self.assertEqual(report["all_trials_accepted_task_rate"], 1 / 3)

    def test_malformed_status_or_operations_cannot_prove_acceptance(self):
        row = {"task": "a", "answer": "yes", "exit_code": 0, "operations": []}
        for field, value in (("exit_code", False), ("exit_code", 0.0),
                             ("operations", None), ("operations", ""), ("operations", {})):
            with self.subTest(field=field, value=value), self.assertRaisesRegex(ValueError, field):
                task_acceptance([{**row, field: value}], {"a": "yes"})

    def test_absent_task_cannot_pass(self):
        with self.assertRaises(ValueError):
            task_acceptance([], {"missing": "yes"})
