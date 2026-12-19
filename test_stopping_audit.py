import json
import unittest

import stopping as study
import stopping_audit as audit


class AuditTests(unittest.TestCase):
    def setUp(self):
        self.events = []

        def ask(key, body):
            _, mode, i, *args = key.split("/")
            msg = body["messages"][0]["content"]
            decisive = study.STATES[int(i)][2] != study.STATES[int(i)][3]
            if mode == "pick":
                letter = next(
                    line[0]
                    for line in msg.splitlines()
                    if line[:2] in ("A ", "B ", "C ", "D ")
                    and line.split()[1] != line.split()[2]
                )
            else:
                word = (
                    "終了"
                    if mode == "joint"
                    or decisive
                    or (mode == "after" and args[0][0] != args[0][1])
                    else "継続"
                )
                letter = next(
                    line[0] for line in msg.splitlines() if line[1:] == " " + word
                )
            text = json.dumps(letter)
            self.events.append(dict(key=key, body=body, response=text, reason="stop"))
            return text, "stop"

        self.result = study.transfer(study.learn(ask))

    def test_reference_and_paired_changes_include_reused_choices(self):
        check = audit.audit(self.events, self.result)
        self.assertEqual(check["before"], dict(continued=32, stopped=64))
        self.assertEqual(check["forced"], 64)
        self.assertEqual(check["paired"]["probe"], dict(gains=256, losses=0))
        self.assertEqual(check["paired"]["stop"], dict(gains=0, losses=0))
        self.assertEqual(
            check["after"]["should_continue"], dict(correct=192, total=192)
        )
        self.assertEqual(check["after"]["should_stop"], dict(correct=1152, total=1152))
        self.assertEqual(check["repeat"], 187)
        self.assertEqual(
            check["paired_updates"],
            {"correct_both": 9, "same_answer": 32, "other": 7},
        )
        self.assertEqual(check["split"]["updated"], 9 * 4 * 4)
        self.assertGreater(check["split"]["complete"], 0)
        self.assertEqual(check["split"]["complete"], check["split"]["updated"] * 4)

    def test_reject_incomplete_grid_and_wrong_resolution(self):
        with self.assertRaises(ValueError):
            audit.audit(self.events[:-1], self.result)
        self.result["split"]["complete"] = 0
        with self.assertRaises(ValueError):
            audit.audit(self.events, self.result)

    def test_reject_changed_joint_or_follow_up_evidence(self):
        for stage in ("joint", "after"):
            event = next(e for e in self.events if "/" + stage + "/" in e["key"])
            msg = event["body"]["messages"][0]
            original = msg["content"]
            msg["content"] = original.replace("観察結果 失敗", "観察結果 成功")
            with self.assertRaises(ValueError):
                audit.audit(self.events, self.result)
            msg["content"] = original
