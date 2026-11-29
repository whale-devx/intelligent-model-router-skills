"""Paired timing comparisons group repetitions by task."""
import unittest

from tools.evaluate_heldout_text import paired_latency


class PairedLatencyTests(unittest.TestCase):
    def test_pairs_by_key_and_omits_whole_task(self):
        left = {("a", 1): .3, ("a", 2): .6, ("b", 1): .7, ("b", 2): .2}
        right = {("b", 2): .1, ("b", 1): .7, ("a", 2): .9, ("a", 1): .4}
        result = paired_latency(left, right)
        self.assertEqual([result[k] for k in ("faster", "tied", "slower")], [2, 1, 1])
        self.assertEqual(result["median_paired_delta_ms"], -50)
        self.assertEqual(result["median_delta_ms_after_omitting_task"], {"a": 50, "b": -200})

    def test_unmatched_repetition_rejected(self):
        with self.assertRaisesRegex(ValueError, "matching"):
            paired_latency({("a", 1): .1}, {("a", 2): .1})
