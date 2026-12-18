import unittest

import induction
from induction_audit import audit, note_stats, paired


def data():
    notes = induction.learn(lambda k, b: ("memo", "stop"))
    return induction.transfer(notes, lambda k, b: ('"自力"', "stop"))


class AuditTests(unittest.TestCase):
    def test_check_labels_and_scores_by_instrument(self):
        results = data()
        report = audit(results)
        self.assertEqual(report["true"]["stable"], 64)
        self.assertEqual(report["true"]["swap"]["both"], 0)
        self.assertEqual(report["true"]["decline"]["both"], 48)
        self.assertEqual(report["true"]["swap"]["total"], 48)
        self.assertEqual(report["minimal"]["swap"]["both"], 16)
        self.assertEqual(report["true"]["utility"], report["direct"]["utility"])
        self.assertEqual(report["minimal"]["utility"], report["oracle"]["utility"])
        results["rows"][0]["scores"]["true"] = -1
        with self.assertRaisesRegex(ValueError, "utility"):
            audit(results)

    def test_duplicate_or_wrong_assignment_fails(self):
        result = data()
        result["rows"][0]["truth"] = "?"
        with self.assertRaisesRegex(ValueError, "truth"):
            audit(result)
        result["rows"][0] = result["rows"][1]
        with self.assertRaisesRegex(ValueError, "grid"):
            audit(result)

    def test_rotations_must_align(self):
        a = dict(truth="甲", actions={"true": ["甲", None, "乙"]})
        b = dict(truth="乙", actions={"true": ["乙", "甲", "乙"]})
        self.assertEqual(
            paired([(a, b)], "true"), dict(total=3, both=1, changed=1, invalid=1)
        )

    def test_note_limits_count_separately(self):
        rows = [
            dict(response=text, reason=why)
            for text, why in [
                ("x" * 141, "stop"),
                ("x" * 139, "length"),
                ("  ", "stop"),
            ]
        ]
        stats = note_stats(rows)
        self.assertEqual(stats["empty"], 1)
        self.assertEqual(stats["clipped"], 1)
        self.assertEqual(stats["capped"], 1)
