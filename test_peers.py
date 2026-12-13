import unittest

from discovery import FIRST, WITHIN
from peers import ARMS, BLOCKS, requests, second_context, compare_curves, call_key


class PeerTests(unittest.TestCase):
    def test_only_prior_policy_crosses_the_channel(self):
        pair = (FIRST, WITHIN)
        self.assertEqual(
            requests("mutual", pair), ((0, FIRST, WITHIN), (1, WITHIN, FIRST))
        )
        self.assertEqual(
            requests("matched", pair), ((0, FIRST, WITHIN), (0, WITHIN, FIRST))
        )
        self.assertEqual(
            requests("one_way", pair), ((0, FIRST, WITHIN), (1, WITHIN, None))
        )
        self.assertEqual(requests("private", pair), ((0, FIRST, None), (1, None, None)))
        self.assertEqual(
            requests("mutual", (None, None)), requests("one_way", (None, None))
        )
        with self.assertRaises(ValueError):
            requests("unknown", pair)

    def test_reuse_requires_identical_request_and_seed(self):
        self.assertNotEqual(call_key("a", 1), call_key("a", 2))
        self.assertNotEqual(call_key("a", 1), call_key("b", 1))
        self.assertEqual(call_key("a", 1), call_key("a", 1))

    def test_feedback_is_delayed_and_private_learning_is_sequential(self):
        previous = (FIRST, WITHIN)
        first = (1, -2, 0, 2)
        self.assertEqual(second_context("private", previous, first), (1, first, None))
        self.assertEqual(second_context("mutual", previous, first), (1, WITHIN, FIRST))
        self.assertEqual(second_context("one_way", previous, first), (1, WITHIN, None))

    def test_acceleration_uses_only_post_exchange_checkpoints(self):
        rows = [
            dict(
                block=b,
                arm=a,
                step=i,
                accuracy=0.5 + (0.1 if a == "mutual" and i == 1 else 0),
            )
            for b in BLOCKS
            for a in ARMS
            for i in range(3)
        ]
        report = compare_curves(rows)
        self.assertAlmostEqual(report["average_minus"]["matched"]["mean"], 0.05)
        self.assertEqual(report["final_minus"]["private"]["mean"], 0)
        self.assertFalse(report["passed"])
        for bad in (rows[1:], rows + rows[:1]):
            with self.assertRaises(ValueError):
                compare_curves(bad)
