import json
import unittest

import matching
from matching_audit import audit, names
from test_matching import perfect


class AuditTests(unittest.TestCase):
    def test_missing_answer_is_not_an_order_flip(self):
        self.assertEqual(
            names([["識別", None], ["予測", "識別"]], "識別"),
            dict(correct=2, invalid=1, total=4, flips=1, paired=1),
        )

    def test_labels_shared_across_procedures_count_once(self):
        def wrong_names(key, body):
            if "/purpose/" in key or "/goal/" in key:
                value, reason = perfect(key, body)
                return ('"予測"' if json.loads(value) == "識別" else '"識別"'), reason
            return perfect(key, body)

        result = matching.run(wrong_names)
        stats = audit(result)
        self.assertEqual(stats["goals"]["separate"]["total"], 40)
        self.assertEqual(stats["goals"]["predict"]["correct"], 0)
        for name in matching.OBJECTIVES:
            part = stats["procedures"][name]
            self.assertEqual(part["purpose"]["total"], 10)
            self.assertEqual(part["both_wrong"], 160)
            self.assertEqual(len(part["layouts"]), 5)
            self.assertEqual(part["by_goal"]["predict"]["fit"]["flips"], 0)
            self.assertEqual(part["layouts"]["bcda"]["match"], 1)
        result["rows"][0]["scores"]["match"] = -1
        with self.assertRaises(ValueError):
            audit(result)
