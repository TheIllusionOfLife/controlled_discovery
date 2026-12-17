import unittest

import reuse_audit


class DiagnosticTests(unittest.TestCase):
    def test_raw_line_audit_is_separate_from_submission(self):
        text = "0\nmax(a,b)+max(c,d)\nexplanation"
        self.assertTrue(reuse_audit.contains_rule(text, "abcd"))
        self.assertFalse(reuse_audit.contains_rule(text, "bcda"))
        self.assertFalse(reuse_audit.contains_rule("use max(a,b)+max(c,d)", "abcd"))

    def test_paired_wins_group_by_history(self):
        rows = [
            dict(
                layout=k,
                direct=0.5,
                arms=dict(live=dict(score=x), static=dict(score=1 - x)),
            )
            for k, x in [
                ("abcd", 1),
                ("abcd", 0),
                ("bcda", 1),
                ("cdab", 0),
                ("cdab", 0),
            ]
        ]
        for control in ("direct", "static"):
            self.assertEqual(
                reuse_audit.paired(rows, control), dict(win=1, tie=1, loss=1)
            )
