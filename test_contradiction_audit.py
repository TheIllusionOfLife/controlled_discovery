import unittest
from copy import deepcopy

import contradiction
import contradiction_audit as audit
from test_contradiction import choose, perfect


class AuditTests(unittest.TestCase):
    def setUp(self):
        self.events = []

        def ask(key, body):
            response, reason = perfect(key, body)
            self.events.append(
                dict(key=key, body=body, response=response, reason=reason)
            )
            return response, reason

        self.result = contradiction.transfer(contradiction.learn(ask))

    def test_reconstructs_paired_observations_and_redundant_controls(self):
        result = audit.audit(self.events, self.result)
        self.assertEqual(result["direct_requests"], 240)
        self.assertEqual(result["vocabulary"]["青"]["own"], 216)
        self.assertEqual(result["order"]["XY"]["own"], 216)
        self.assertEqual(result["both_checks_correct"], 432)
        self.assertEqual(result["invalid"], 0)
        self.assertEqual(result["repeat"], 59)

    def test_cross_rotations_and_separate_check_errors_from_final_errors(self):
        events = []

        def ask(key, body):
            if "/check/" in key and key.endswith("/0"):
                response, reason = choose(body, "Xのみ")
            elif "/update/" in key and key.endswith("/0"):
                response, reason = choose(body, "両方")
            else:
                response, reason = perfect(key, body)
            events.append(dict(key=key, body=body, response=response, reason=reason))
            return response, reason

        result = contradiction.transfer(contradiction.learn(ask))
        report = audit.audit(events, result)
        self.assertEqual(report["both_checks_correct"], 16 * 2 * 2 * 3)
        self.assertEqual(report["own_correct_given_correct_checks"], 16 * 2 * 2 * 2)
        self.assertEqual(result["rule"]["pairs"], 192)
        self.assertEqual(result["own"]["pairs"], 128)

    def test_reject_missing_duplicate_or_changed_evidence(self):
        for events in (self.events[:-1], self.events + [self.events[0]]):
            with self.assertRaises(ValueError):
                audit.audit(events, self.result)
        for part in ("/direct/", "/??/", "/check/"):
            events = deepcopy(self.events)
            e = next(e for e in events if part in e["key"])
            m = e["body"]["messages"][0]
            m["content"] = m["content"].replace("観察結果 ", "観察結果 異常", 1)
            with self.assertRaises(ValueError):
                audit.audit(events, self.result)

    def test_reject_incorrect_scoring_or_decision(self):
        for key in ("preserve", "same", "single", "pairs", "ambiguous", "decision"):
            result = deepcopy(self.result)
            if key == "decision":
                result["advance"] = False
            else:
                result["own"][key] += 1
            with self.assertRaises(ValueError):
                audit.audit(self.events, result)
