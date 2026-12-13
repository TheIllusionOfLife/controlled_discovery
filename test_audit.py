import unittest
from audit import paired_changes, summarize, RecordedCalls


class AuditTests(unittest.TestCase):
    def test_pair_on_instance_and_block(self):
        before = {(1, 1): "AB", (2, 1): "AB", (3, 1): "BC"}
        after = {(1, 1): "BA", (2, 1): "AC", (3, 1): "BC"}
        self.assertEqual(
            paired_changes(before, after), dict(first=1, either=2, unordered=1, total=3)
        )
        with self.assertRaises(ValueError):
            paired_changes(before, {(1, 1): "AB"})

    def test_prompt_mismatch_fails_closed(self):
        row = dict(
            event="inference",
            sampling_seed=0,
            prompt="original",
            response="A",
            input_tokens=2,
            output_tokens=3,
            latency_ns=2,
        )
        with self.assertRaises(ValueError):
            RecordedCalls([row]).call("changed", 0, "AB")
        with self.assertRaises(ValueError):
            RecordedCalls([row]).call("original", 0, "BC")
        self.assertEqual(RecordedCalls([row]).call("original", 0, "AB")[0], "A")

    def test_missing_trajectory_rejected(self):
        with self.assertRaises(ValueError):
            summarize([], 5)
