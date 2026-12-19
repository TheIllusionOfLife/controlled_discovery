import unittest

import selection
import selection_audit as audit
from test_selection import perfect


class SelectionAuditTests(unittest.TestCase):
    def test_arity_and_shared_names(self):
        data = selection.run(perfect)
        report = audit.audit(data)
        self.assertEqual(report["purpose"]["learned"]["correct"], 15)
        self.assertEqual(report["goals"]["within"]["free"]["correct"], 30)
        self.assertEqual(report["goals"]["one"]["match"]["counts"]["self"], 270)
        self.assertEqual(report["goals"]["predict"]["name"]["total"], 60)
        self.assertEqual(report["layouts"]["cbad"]["free"], 1)
        self.assertEqual(report["invalid"], 0)
        data["rows"][2]["utilities"][0] = -1
        with self.assertRaisesRegex(ValueError, "utility"):
            audit.audit(data)

    def test_invalids_count_once_and_order_changes_require_complete_answers(self):
        result = selection.run(lambda k, b: ("", "length"))
        self.assertEqual(audit.audit(result)["invalid"], 450)
        summary = audit.describe(
            [["self", None, "learned"], ["self"] * 3, ["self", "self", "counter"]],
            "self",
        )
        self.assertEqual(summary["changed"], 1)
        self.assertEqual(summary["invalid"], 1)
        self.assertEqual(summary["correct"], 6)
        self.assertEqual(summary["complete"], 2)

    def test_instrument_outcome_and_match_must_be_reconstructible(self):
        data = selection.run(perfect)
        row = data["rows"][0]
        row["match"][0] = "self"
        with self.assertRaisesRegex(ValueError, "route"):
            audit.audit(data)
        row["match"][0] = "learned"
        row["scores"]["free"] = -1
        with self.assertRaisesRegex(ValueError, "score"):
            audit.audit(data)

    def test_decline_reason_distinguishes_recognition_from_missing_tags(self):
        row = {"goals": ["その他", "予測", "識別"]}
        names = {"learned": ["予測"], "counter": ["予測"]}
        self.assertEqual(
            audit.declines(row, names),
            {"other": 1, "collision": 1, "missing": 1},
        )
        names["counter"] = ["識別"]
        self.assertEqual(audit.declines(row, names), {"other": 1})
