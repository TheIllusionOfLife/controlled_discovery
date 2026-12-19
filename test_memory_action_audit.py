import json
import unittest

import memory_action as study
import memory_action_audit as audit


class MemoryAuditTests(unittest.TestCase):
    def setUp(self):
        self.events = []

        def ask(key, body):
            _, mode, i, *args = key.split("/")
            if mode == "act":
                note, s, r = args
                answer = json.dumps("ABCD"[((2 if note == "XY" else 3) - int(r)) % 4])
            else:
                case, r = args
                # Always predict the current experiment alone, even when redundant.
                label = (
                    "両方"
                    if case[0] == case[1]
                    else "Xのみ"
                    if case[0] == case[2]
                    else "Yのみ"
                )
                answer = json.dumps(
                    next(
                        line[0]
                        for line in body["messages"][0]["content"].splitlines()
                        if line.endswith(" " + label)
                    )
                )
            self.events.append(dict(key=key, body=body, response=answer, reason="stop"))
            return answer, "stop"

        self.result = study.transfer(study.learn(ask))

    def test_following_the_note_can_resolve_but_a_redundant_update_can_forget(self):
        report = audit.audit(self.events, self.result)
        self.assertEqual(report["policies"]["own"]["probe"], 536)
        self.assertEqual(report["policies"]["own"]["strict"], 1608)
        self.assertEqual(
            report["updates"]["redundant_after_single"], dict(correct=0, total=96)
        )
        self.assertEqual(
            report["updates"]["redundant_after_tie"], dict(correct=48, total=48)
        )
        self.assertEqual(
            report["updates"]["informative_after_tie"], dict(correct=96, total=96)
        )
        self.assertEqual(report["vs_none"]["probe"], dict(gains=536, losses=0))
        self.assertEqual(report["vs_none"]["stop"], dict(gains=0, losses=32))

    def test_reject_omitted_or_reassigned_data(self):
        with self.assertRaises(ValueError):
            audit.audit(self.events[:-1], self.result)
        self.result["summary"]["own"]["resolved"] = 0
        with self.assertRaises(ValueError):
            audit.audit(self.events, self.result)

    def test_reject_changed_control_prompt(self):
        event = next(e for e in self.events if "/none/" in e["key"])
        event["body"]["messages"][0]["content"] += "!"
        with self.assertRaises(ValueError):
            audit.audit(self.events, self.result)

    def test_program_trigger_is_separate_from_the_memory_intervention(self):
        report = audit.audit(self.events, self.result)
        forced = report["program_trigger"]
        self.assertEqual(forced["asked"], 67 * 6)
        self.assertEqual(forced["premature"], 5 * 6)
        self.assertEqual(forced["unnecessary"], 4 * 6)
        self.assertEqual(forced["correct_stop"], 140 * 6)
        self.assertEqual(forced["right_singleton"], 123 * 6)
        self.assertEqual(forced["resolved"], 3 * forced["informative"])
        self.assertEqual(forced["ideal_resolved"], 67 * 6 * 3)
        self.assertLess(forced["informative"], forced["asked"])
