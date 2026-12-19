import json
import unittest

import comparison_length as sensitivity
from test_comparison_transfer import learner


class LengthTests(unittest.TestCase):
    def test_only_the_two_unedited_overlength_notes_require_new_calls(self):
        observed = {}
        original = json.loads((sensitivity.ROOT / "transfer.json").read_text())

        def ask(key, body):
            self.assertTrue(key.startswith("length45/"))
            self.assertNotIn(key, observed)
            observed[key] = body["messages"][0]["content"].splitlines()[0]
            return learner(key, body)

        result = sensitivity.run(ask)
        self.assertEqual(len(observed), 320)
        self.assertEqual(result["feedback"], original["feedback"])
        self.assertEqual(result["bare"], original["bare"])
        self.assertEqual(result["practice"]["complete"], 16)
        self.assertEqual(result["lengths"], [101, 106])
        self.assertEqual(result["invalid"], 0)
        raw = (sensitivity.ROOT / "learn.jsonl").read_text().splitlines()
        for i in (2, 6):
            prefix = "引継ぎメモ " + json.loads(raw[i])["response"]
            self.assertEqual(list(observed.values()).count(prefix), 160)
        self.assertEqual(original["practice"]["complete"], 18)

    def test_keep_other_exclusions_and_fail_on_changed_primary(self):
        for text, reason in (
            ("成功" * 60, "stop"),
            ("文" * 105, "length"),
            ("文" * 100, "stop"),
        ):
            with self.assertRaises(ValueError):
                sensitivity.restore(dict(response=text, reason=reason))
        with self.assertRaises(ValueError):
            sensitivity.run(learner, expected={})
