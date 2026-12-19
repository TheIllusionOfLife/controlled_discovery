import json
import unittest
from collections import defaultdict
from copy import deepcopy

import comparison_transfer as study
from test_single_update import answer


def teacher(key, body):
    _, arm, order = key.split("/")
    return ("照合する" if arm == "feedback" else "練習する") + order, "stop"


def learner(key, body):
    text = body["messages"][0]["content"]
    lines = text.splitlines()
    same = lines[-5].split()[1] == lines[-4].split()[1]
    yes = same == ("一致" in lines[-3])
    return answer(body, yes if "照合する" in text else True)


class TransferTests(unittest.TestCase):
    def test_practice_differs_only_in_feedback_with_all_errors_kept(self):
        prompts = defaultdict(dict)

        def ask(key, body):
            _, arm, order = key.split("/")
            text = body["messages"][0]["content"]
            prompts[order][arm] = (body["options"], text)
            for a, b in study.TARGETS:
                self.assertNotIn(a, text)
                self.assertNotIn(b, text)
            return teacher(key, body)

        data = study.learn(ask)
        self.assertEqual(len(prompts), 4)
        histories = set()
        for arms in prompts.values():
            opts, msg = arms["feedback"]
            hidden_opts, hidden = arms["practice"]
            self.assertEqual(opts, hidden_opts)
            rows = [
                s.split("／")
                for s in msg.splitlines()
                if s.startswith(("失敗／", "成功／"))
            ]
            self.assertEqual(len(rows), 32)
            self.assertEqual(sum(r[-1] != r[-2] for r in rows), 6)
            for x, y, question, own, correct in rows:
                self.assertEqual(correct == "はい", (x == y) == (question == "一致"))
            masked = "\n".join(
                line.rsplit("／", 1)[0] + "／不明"
                if line.startswith(("失敗／", "成功／"))
                else line
                for line in msg.splitlines()
            )
            self.assertEqual(masked, hidden)
            histories.add(msg)
        self.assertEqual(len(histories), 4)
        data["notes"]["feedback"][0] = "変更"
        with self.assertRaises(ValueError):
            study.transfer(learner, data)

    def test_new_sessions_have_only_the_note_and_target_and_matched_settings(self):
        notes = study.learn(teacher)
        seen = set()
        variants = defaultdict(list)

        def ask(key, body):
            self.assertNotIn(key, seen)
            seen.add(key)
            self.assertEqual(len(body["messages"]), 1)
            msg = body["messages"][0]["content"]
            self.assertNotIn("／", msg)
            lines = msg.splitlines()
            self.assertIn(len(lines), (5, 6))
            self.assertEqual(body["format"]["enum"], ["A", "B"])
            variants[tuple(lines[-5:])].append(body["options"])
            return learner(key, body)

        baseline = deepcopy(notes)
        result = study.transfer(ask, notes)
        self.assertEqual(notes, baseline)
        self.assertEqual(len(seen), 1440)
        self.assertEqual(len(variants), 160)
        for opts in variants.values():
            self.assertEqual(len(opts), 9)
            self.assertTrue(all(o == opts[0] for o in opts))
        self.assertTrue(result["advance"])
        self.assertEqual(result["feedback"]["complete"], 64)
        self.assertEqual(result["feedback"]["pairs"], 512)
        self.assertEqual(result["feedback"]["preserve"], 1024)
        self.assertEqual(result["feedback"]["ambiguous"], 512)
        self.assertEqual(result["practice"]["complete"], 0)
        self.assertEqual(result["paired"]["practice"], dict(gains=64, losses=0))

    def test_reject_example_leakage_share_identical_inputs_and_fail_caps(self):
        for invalid in ("予測は失敗", "成功／成功", study.TARGETS[0][0], ""):
            data = study.learn(lambda *_: (invalid, "stop"))
            self.assertEqual(data["notes"]["feedback"], [""] * 4)
        calls = []

        def ask(key, body):
            calls.append(key)
            return '"A"', "length"

        result = study.transfer(ask, data)
        self.assertEqual(len(calls), 160)
        self.assertFalse(result["advance"])
        self.assertEqual(result["feedback"]["complete"], 0)
        self.assertEqual(result["feedback"]["ambiguous"], 0)

    def test_no_advantage_over_bare_fails_even_if_perfect(self):
        notes = study.learn(teacher)

        def all_correct(key, body):
            body["messages"][0]["content"] = (
                "照合する\n" + body["messages"][0]["content"]
            )
            return learner(key, body)

        result = study.transfer(all_correct, notes)
        self.assertEqual(result["bare"]["complete"], 64)
        self.assertFalse(result["advance"])
