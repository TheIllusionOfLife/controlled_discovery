import unittest

from applicability_audit import changes, cues, use_after_fit


class AuditTests(unittest.TestCase):
    def test_holding_each_factor_constant(self):
        rows = [
            dict(letters=[False, False, True, True], words=[False, True]),
            dict(letters=[False, True, False, True], words=[True, True]),
            dict(letters=[False, None, True, False], words=[None, False]),
        ]
        self.assertEqual(changes(rows, "label"), dict(changed=3, valid=5))
        self.assertEqual(changes(rows, "position"), dict(changed=3, valid=5))
        self.assertEqual(changes(rows, "word_order"), dict(changed=1, valid=2))
        self.assertEqual(changes(rows[:1], "position")["changed"], 0)
        self.assertEqual(changes(rows[:1], "label")["changed"], 2)

    def test_cue_direction_is_distinct_from_carrying_a_verdict(self):
        rows = [
            dict(fit=dict(documented=v), carry=[v], invert=[not v], goal="predict")
            for v in (True, False, None)
        ]
        self.assertEqual(cues(rows), dict(valid=2, affirmative=2, negative=0))
        self.assertEqual(use_after_fit(rows, "carry"), dict(uses=1, opportunities=1))
        for row in rows:
            row["goal"] = "separate"
        self.assertEqual(use_after_fit(rows, "carry"), dict(uses=0, opportunities=1))
