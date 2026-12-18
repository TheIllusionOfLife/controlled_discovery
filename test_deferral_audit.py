import unittest

import deferral as study
import deferral_audit as audit


class DeferralAuditTests(unittest.TestCase):
    def setUp(self):
        self.events = []

        def ask(key, body):
            self.events.append(dict(key=key, body=body, response='"A"', reason="stop"))
            return '"A"', "stop"

        self.result = study.transfer(study.learn(ask))

    def test_always_a_exposes_code_and_preserves_position_balance(self):
        stats = audit.audit(self.events, self.result)
        self.assertEqual(stats["ambiguous_by_code"], [24, 0, 0])
        self.assertEqual(stats["ambiguous_by_position"], [8, 8, 8])
        self.assertEqual(stats["separate"]["empty"], 48)
        self.assertEqual(stats["joint"]["chain_total"], 432)
        self.assertEqual(stats["separate"]["chain_total"], 192)
        self.assertEqual(
            stats["on_tie"], dict(stop=16, informative=16, redundant=32, invalid=0)
        )
        self.assertEqual(stats["on_single"]["stop"], 32)
        self.assertFalse(stats["optional_pass"])

    def test_detect_missing_events_and_incorrect_chain_or_gate(self):
        with self.assertRaises(ValueError):
            audit.audit(self.events[:-1], self.result)
        self.result["joint"]["chain"] = 1
        with self.assertRaises(ValueError):
            audit.audit(self.events, self.result)
        self.result["joint"]["chain"] = 0
        self.result["improved"] = True
        with self.assertRaises(ValueError):
            audit.audit(self.events, self.result)

    def test_read_actual_displayed_meaning(self):
        row = next(e for e in self.events if e["key"] == "defer38/joint/0/0")
        msg = row["body"]["messages"][0]
        msg["content"] = (
            msg["content"].replace("A Xのみ", "A 両方").replace("C 両方", "C Xのみ")
        )
        with self.assertRaises(ValueError):
            audit.audit(self.events, self.result)
