import unittest
from copy import deepcopy

import single_update
import single_update_audit as audit
from test_single_update import accurate, answer


def replay(fn):
    events = []

    def ask(key, body):
        text, reason = fn(key, body)
        events.append(dict(key=key, body=body, response=text, reason=reason))
        return text, reason

    result = single_update.transfer(single_update.learn(ask))
    return events, result


class AuditTests(unittest.TestCase):
    def test_every_comparison_right_but_integration_fails(self):
        events, result = replay(
            lambda k, b: answer(b, True) if "/combine/" in k else accurate(k, b)
        )
        check = audit.audit(events, result)
        self.assertEqual(check["clean_pairs"], 64)
        self.assertEqual(check["model_on_clean"], 0)
        self.assertEqual(check["color"]["single"], 32)
        self.assertEqual(check["outcome"]["table"], 32)
        self.assertEqual(
            check["correct_by_input"]["combine"], dict(agree=4, conflict=12)
        )
        self.assertEqual(
            check["correct_by_input"]["single"], dict(agree=32, conflict=32)
        )

    def test_reject_missing_duplicate_wrong_word_or_score(self):
        events, result = replay(accurate)
        for bad in (events[:-1], events + [events[0]]):
            with self.assertRaises(ValueError):
                audit.audit(bad, result)
        for arm in ("table", "single", "combine"):
            changed = deepcopy(events)
            event = next(e for e in changed if "/" + arm + "/" in e["key"])
            msg = event["body"]["messages"][0]
            msg["content"] = (
                msg["content"]
                .replace("観察結果 ", "観察結果 変更")
                .replace("一回目の判定 ", "一回目の判定 変更")
            )
            with self.assertRaises(ValueError):
                audit.audit(changed, result)
        for arm in ("single", "table", "direct", "model"):
            changed = deepcopy(result)
            changed[arm]["both"]["pairs"] -= 1
            with self.assertRaises(ValueError):
                audit.audit(events, changed)
        result["advance"] = False
        with self.assertRaises(ValueError):
            audit.audit(events, result)

    def test_no_credit_for_incomplete_responses(self):
        events, result = replay(lambda *args: ('"A"', "length"))
        report = audit.audit(events, result)
        self.assertEqual(report["invalid"], 480)
        self.assertEqual(report["clean_pairs"], 0)
