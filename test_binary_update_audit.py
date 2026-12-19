import json
import unittest
from copy import deepcopy

import binary_update
import binary_update_audit as audit
from test_binary_update import accurate


def replay(answer):
    events = []

    def ask(key, body):
        text, reason = answer(key, body)
        events.append(dict(key=key, body=body, response=text, reason=reason))
        return text, reason

    return events, binary_update.transfer(binary_update.learn(ask))


class AuditTests(unittest.TestCase):
    def test_reconstructs_controls_prior_and_both_directions(self):
        events, result = replay(accurate)
        check = audit.audit(events, result)
        self.assertEqual(check["letter"]["pairs"], 9)
        self.assertEqual(check["name"]["pairs"], 3)
        self.assertEqual(check["name"]["preserve"], 60)
        self.assertEqual(check["letter"]["ambiguous"], 38)
        for kind in ("match", "conflict"):
            self.assertEqual(check[kind]["move"], 0)
            self.assertEqual(check[kind]["relabel"], 0)
            self.assertEqual(check[kind]["correct"], 640)
        self.assertEqual(check["color"]["both"], 32)
        self.assertEqual(check["outcome"]["both"], 32)

    def test_distinguish_fixed_letter_and_fixed_position(self):
        for fixed in ("letter", "position"):

            def answer(key, body):
                lines = body["messages"][0]["content"].splitlines()
                return json.dumps("A" if fixed == "letter" else lines[-2][0]), "stop"

            events, result = replay(answer)
            check = audit.audit(events, result)
            self.assertEqual(check["match"]["relabel"], 320 if fixed == "letter" else 0)
            self.assertEqual(check["match"]["move"], 320 if fixed == "position" else 0)

    def test_reject_changed_context_or_question_dropped_responses_and_wrong_scores(
        self,
    ):
        events, result = replay(accurate)
        for invalid in (events[:-1], events + [events[0]]):
            with self.assertRaises(ValueError):
                audit.audit(invalid, result)
        for idx in (3, 7, 8, 9):
            changed = deepcopy(events)
            msg = changed[0]["body"]["messages"][0]
            lines = msg["content"].splitlines()
            lines[idx] = "変更" + lines[idx]
            msg["content"] = "\n".join(lines)
            with self.assertRaises(ValueError):
                audit.audit(changed, result)
        for kind, metric in (
            ("both", "pairs"),
            ("match", "correct_flips"),
            ("conflict", "empty"),
            ("both", "preserve"),
        ):
            changed = deepcopy(result)
            changed[kind][metric] += 1
            with self.assertRaises(ValueError):
                audit.audit(events, changed)
        result["advance"] = False
        with self.assertRaises(ValueError):
            audit.audit(events, result)
