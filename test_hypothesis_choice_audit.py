import unittest

import hypothesis_choice as study
import hypothesis_choice_audit as audit


class ChoiceAuditTests(unittest.TestCase):
    def setUp(self):
        def ask(key, body):
            if "/query/" in key:
                return '"A"', "stop"
            if "/rules/" in key:
                return '"X"', "stop"
            msg = body["messages"][0]["content"]
            names = [
                k
                for k in "XY"
                if k + "予測 " + msg.split("観察結果 ")[1].splitlines()[0] in msg
            ]
            return ('"Z"' if len(names) == 2 else '"' + names[0] + '"'), "stop"

        self.archive = study.learn(ask)
        self.result = study.transfer(self.archive)

    def test_position_and_label_shortcut_vs_correct_filter(self):
        check = audit.audit(self.archive, self.result)
        self.assertEqual(check["rules"]["positions"], [576, 0, 0])
        self.assertEqual(check["rules"]["stable"], 0)
        self.assertEqual(check["rules"]["both_swaps"], 0)
        self.assertEqual(check["table"]["both_swaps"], 96)
        self.assertEqual(check["rules"]["by_target"]["Z"], [384, 0, 0])
        self.assertEqual(check["table"]["by_target"]["Z"], [0, 0, 384])
        self.assertEqual(check["table"]["by_target"]["X"], [192, 0, 0])
        self.assertEqual(check["table"]["joint_uniform"], 1 / 3)
        self.assertEqual(check["table_vs_rules"]["both"], dict(gains=192, losses=0))
        self.assertEqual(
            check["table_vs_rules"]["ambiguous"], dict(gains=384, losses=0)
        )
        self.assertEqual(check["prior"], dict(selected=70, both=1))

    def test_reject_misassigned_totals_and_wrong_gate(self):
        summary = self.result["summary"]["table"]
        summary["selected"] += 1
        with self.assertRaises(ValueError):
            audit.audit(self.archive, self.result)
        summary["selected"] -= 1
        summary["advance"] = True
        with self.assertRaises(ValueError):
            audit.audit(self.archive, self.result)

    def test_reject_changed_observations_and_missing_choice(self):
        row = self.archive["blocks"][0]["table"]["1"]
        row["queries"].pop()
        checksum = study.induction.digest(self.archive["blocks"])
        self.archive["sha256"] = self.result["sha256"] = checksum
        with self.assertRaises(ValueError):
            audit.audit(self.archive, self.result)
