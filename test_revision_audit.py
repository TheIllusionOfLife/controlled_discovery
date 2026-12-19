import json
import unittest

import revision
import revision_audit as audit


class RevisionAuditTests(unittest.TestCase):
    def setUp(self):
        self.events = []

        def ask(key, _):
            rule = {"甲": "***", "乙": "***"}
            if key == "revision35/0/0/errors/1":
                rule = {"甲": "00*", "乙": "1*0"}
            if key == "revision35/0/0/count/1":
                rule = {"甲": "001", "乙": "110"}
            text = json.dumps(rule)
            self.events.append(dict(key=key, response=text, reason="stop"))
            return text, "stop"

        self.archive = revision.learn(ask)
        self.result = revision.transfer(self.archive)

    def report(self):
        return audit.audit(self.events, self.archive, self.result)

    def test_first_fit_may_overfit_and_a_later_proposal_can_lose_it(self):
        report = self.report()
        self.assertEqual(report["fits"], {1: 8, 2: 16, 4: 8})
        self.assertEqual(report["uniform"], 0.75)
        self.assertEqual(report["errors"]["stored"], 1)
        self.assertEqual(report["errors"]["correct_on_stored"], 2)
        self.assertEqual(report["count"]["correct_on_stored"], 0)
        self.assertEqual(report["errors"]["raw_fits"], [0, 1, 0])
        self.assertEqual(report["errors"]["raw_correct"], [32, 34, 32])
        self.assertEqual(report["vs_count"], dict(wins=2, losses=0, world_wins=1))
        self.assertEqual(report["minimal"]["swap_correct"], 16)
        self.assertEqual(report["count"]["utility"], report["direct"]["utility"])

    def test_reject_lost_events_and_wrong_actions(self):
        self.events.append(self.events[0])
        with self.assertRaises(ValueError):
            self.report()
        self.events.pop()
        self.result["rows"][0]["actions"]["errors"] = "自力"
        with self.assertRaises(ValueError):
            self.report()

    def test_reject_alternative_fitting_pair(self):
        self.archive["rules"]["0/0"]["errors"] = {"甲": "001", "乙": "110"}
        with self.assertRaises(ValueError):
            self.report()

    def test_audit_detects_swapped_environment_counts_and_bad_decision(self):
        summary = self.result["summary"]
        counts = summary["errors"]["correct_by_world"]
        counts[0], counts[1] = counts[1], counts[0]
        with self.assertRaises(ValueError):
            self.report()
        counts[0], counts[1] = counts[1], counts[0]
        summary["advance"] = True
        with self.assertRaises(ValueError):
            self.report()

    def test_separate_missing_rules_from_overly_specific_matches(self):
        report = self.report()
        self.assertEqual(
            report["count"]["tool_misses"],
            {"no_rule": 30, "exact_triple": 2, "other": 0},
        )
        self.assertEqual(
            report["errors"]["tool_misses"],
            {"no_rule": 30, "exact_triple": 0, "other": 0},
        )
        self.assertEqual(report["count"]["simplified_correct"], 34)
        self.assertEqual(report["errors"]["simplified_correct"], 34)
