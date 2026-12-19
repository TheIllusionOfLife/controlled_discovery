import unittest
from copy import deepcopy

import comparison_transfer as study
import comparison_transfer_audit as audit
from test_comparison_transfer import learner, teacher


def capture(events, respond):
    def record(key, body):
        body["options"]["num_ctx"] = 2048
        response, reason = respond(key, body)
        events.append(dict(key=key, body=body, response=response, reason=reason))
        return response, reason

    return record


class AuditTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.reviews, cls.choices = [], []

        def write(key, body):
            if key == "learn45/practice/1":
                return "文" * 101, "stop"
            return teacher(key, body)

        cls.notes = study.learn(capture(cls.reviews, write))
        cls.scores = study.transfer(capture(cls.choices, learner), cls.notes)

    def test_rebuild_from_printed_words_and_choices(self):
        check = audit.audit(self.reviews, self.choices, self.notes, self.scores)
        self.assertEqual(check["review_errors"], 6)
        self.assertEqual(check["excluded"], ["learn45/practice/1"])
        self.assertEqual(check["invalid"], 0)
        self.assertEqual(check["by_order"]["feedback"], [16] * 4)
        self.assertEqual(check["by_order"]["practice"], [0] * 4)
        self.assertEqual(check["bare_repeated"], 12)

    def test_reject_changed_review_or_note(self):
        reviews = deepcopy(self.reviews)
        msg = reviews[1]["body"]["messages"][0]
        msg["content"] = msg["content"].replace("不明", "はい", 1)
        with self.assertRaises(ValueError):
            audit.audit(reviews, self.choices, self.notes, self.scores)
        reviews = deepcopy(self.reviews)
        reviews[0]["response"] = "変更"
        with self.assertRaises(ValueError):
            audit.audit(reviews, self.choices, self.notes, self.scores)

    def test_reject_incomplete_duplicate_or_unmatched_calls(self):
        bad = deepcopy(self.choices[0])
        bad["body"]["options"]["seed"] += 1
        extra = deepcopy(self.choices[0])
        extra["body"]["messages"][0]["content"] = (
            "例\n" + extra["body"]["messages"][0]["content"]
        )
        for prefix in ([], [self.choices[1]], [bad], [extra]):
            with self.assertRaises(ValueError):
                audit.audit(
                    self.reviews, prefix + self.choices[1:], self.notes, self.scores
                )

    def test_reject_changed_primary_and_control_counts(self):
        for field in ("complete", "pairs", "preserve", "ambiguous", "correct"):
            result = deepcopy(self.scores)
            result["practice"][field] += 1
            with self.assertRaises(ValueError):
                audit.audit(self.reviews, self.choices, self.notes, result)
