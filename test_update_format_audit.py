import unittest
from copy import deepcopy

import update_format as study
import update_format_audit as audit
from test_update_format import informative


class AuditTests(unittest.TestCase):
    def setUp(self):
        self.events = []

        def ask(key, body):
            text, reason = informative(key, body)
            self.events.append(dict(key=key, body=body, response=text, reason=reason))
            return text, reason

        self.scores = study.transfer(study.learn(ask))

    def test_reconstructs_previous_direct_scores_and_conflicting_positions(self):
        result = audit.audit(self.events, self.scores)
        self.assertEqual(result["repeat"], 46)
        self.assertEqual(result["away"], dict(letter=92, first=92, other=92))
        self.assertEqual(result["prior_raw"]["pairs"], 9)
        self.assertEqual(result["prior_raw"]["preserve"], 43)
        self.assertEqual(result["prior_raw"]["ambiguous"], 38)

    def test_semantic_stability_changing_only_order_or_only_letters(self):
        for fixed in ("letter", "position"):
            events = []

            def ask(key, body):
                response, reason = informative(key, body)
                if "/code/" in key:
                    if fixed == "letter":
                        response = '"A"'
                    else:
                        response = (
                            '"'
                            + body["messages"][0]["content"].splitlines()[-3][0]
                            + '"'
                        )
                events.append(
                    dict(key=key, body=body, response=response, reason=reason)
                )
                return response, reason

            result = study.transfer(study.learn(ask))
            report = audit.audit(events, result)
            self.assertEqual(
                report["stable_moving_lines"], 138 if fixed == "letter" else 0
            )
            self.assertEqual(
                report["stable_relabeling"], 138 if fixed == "position" else 0
            )

    def test_detect_changed_evidence_missing_or_duplicate_calls(self):
        for events in (self.events[:-1], self.events + [self.events[0]]):
            with self.assertRaises(ValueError):
                audit.audit(events, self.scores)
        for kind in ("code", "name", "raw", "schema"):
            events = deepcopy(self.events)
            e = next(e for e in events if f"/{kind}/" in e["key"])
            m = e["body"]["messages"][0]
            m["content"] = "変更" + m["content"]
            with self.assertRaises(ValueError):
                audit.audit(events, self.scores)

    def test_reject_incorrect_consistency_replay_or_decision(self):
        for branch, metric in (
            ("name", "consistent"),
            ("raw", "pairs"),
            ("menu", "correct"),
            ("code", "first"),
            ("own", "preserve"),
        ):
            scores = deepcopy(self.scores)
            group = scores["code"]["own"] if branch == "own" else scores[branch]
            group[metric] += 1
            with self.assertRaises(ValueError):
                audit.audit(self.events, scores)
        self.scores["advance"] = True
        with self.assertRaises(ValueError):
            audit.audit(self.events, self.scores)
