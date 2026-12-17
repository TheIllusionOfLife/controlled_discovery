import unittest
from unittest.mock import Mock


class ExecutionAuditTests(unittest.TestCase):
    def test_held_counts_and_missing_choices(self):
        import execution as e
        import execution_audit as a

        log = Mock(return_value=("", "length"))
        sample = e.run(log, {"live3": "rule"}, "unit", 4, True)
        report = a.audit(sample)
        self.assertEqual(report["methods"]["live3"]["table"]["complete"], 0)
        self.assertEqual(report["methods"]["live3"]["free"]["paired"], 0)
        self.assertEqual(report["methods"]["live3"]["enum"]["rotation_matches"], 0)
        sample["cases"][0]["actual"][0] += 1
        with self.assertRaises(ValueError):
            a.audit(sample)

    def test_exact_expressions_and_wrong_but_legal_rules(self):
        import execution_audit as a

        self.assertTrue(a.exact("max(a,b)+max(c,d)", "abcd"))
        self.assertTrue(a.exact("a+b+c+d-min(c,b)-min(a,d)", "bcda"))
        self.assertFalse(a.exact("max(a+c,b+d)", "abcd"))
        self.assertFalse(a.exact("a/0", "abcd"))
        self.assertFalse(a.exact(None, "abcd"))

    def test_blank_control_can_prevent_attribution(self):
        import execution_audit as a

        results = dict(initial=0.60, private3=0.61, live3=0.70, reset=0.63, blank=0.70)
        self.assertFalse(a.gate(results)["coaching"])
        results["blank"] = 0.63
        self.assertTrue(a.gate(results)["accumulation"])
        results["reset"] = 0.69
        self.assertFalse(a.gate(results)["accumulation"])

    def test_secondary_parser_never_chooses_a_line_by_score(self):
        import execution as e
        import execution_audit as a

        def ask(key, body):
            if key.startswith("expression/"):
                return "0\n1", "stop"
            return "A", "stop"

        r = e.run(ask, {"live3": "rule"}, "unit", 4)
        r["rules"]["live3"] = [
            "0\n1",
            "1\ninvalid",
            None,
            "1\n```",
            None,
            None,
            None,
            None,
        ]
        result = a.last_line(r)
        self.assertEqual(result["live3"]["valid"], 4)
        self.assertEqual(result["blank"]["valid"], 32)
        self.assertEqual(result["live3"]["exact_rules"], [])
        self.assertEqual(r["rules"]["live3"][0], "0\n1")
