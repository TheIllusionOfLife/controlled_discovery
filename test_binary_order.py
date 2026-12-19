import unittest
from pathlib import Path

import binary_order as study
from memory_action_audit import read
from test_binary_update import accurate


class OrderTests(unittest.TestCase):
    def setUp(self):
        path = Path(__file__).parent / "evidence/binary43/learn.jsonl"
        self.original = {
            e["key"]: e
            for e in read(path)
            if e["key"].split("/")[2][0] != e["key"].split("/")[2][1]
        }

    def test_reverse_only_observations_match_seed_and_count_both_outcomes(self):
        def ask(key, body):
            e = self.original.pop(key.replace("order43/", "binary43/"))
            msg = e["body"]["messages"][0]
            lines = msg["content"].splitlines()
            msg["content"] = "\n".join(
                lines[:1] + lines[5:8] + lines[4:5] + lines[1:4] + lines[8:]
            )
            self.assertEqual(body, e["body"])
            return accurate(key, body)

        self.assertEqual(len(self.original), 512)
        result = study.run(ask)
        self.assertFalse(self.original)
        self.assertEqual(result["both"]["reverse"], 64)
        self.assertEqual(result["both"]["correct_in_both_orders"], 2)
        self.assertEqual(result["match"]["gains"], 57)
        self.assertEqual(result["conflict"]["gains"], 60)
        self.assertEqual(result["match"]["losses"], 0)

    def test_unchanged_replies_retain_earlier_errors_and_invalid_never_pass(self):
        def same(key, body):
            e = self.original[key.replace("order43/", "binary43/")]
            return e["response"], e["reason"]

        result = study.run(same)
        self.assertEqual(result["match"]["changed_sets"], 0)
        self.assertEqual(result["conflict"]["changed_sets"], 0)
        self.assertEqual(result["both"]["reverse"], 2)
        result = study.run(lambda *_: ('"A"', "length"))
        self.assertEqual(result["both"]["reverse"], 0)
        self.assertEqual(result["both"]["losses"], 2)
