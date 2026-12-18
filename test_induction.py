import io
import json
import unittest
from collections import Counter
from unittest.mock import Mock

import induction as study


class InductionTests(unittest.TestCase):
    def test_hidden_tools_have_real_distinct_optima(self):
        self.assertEqual(len(study.WORLDS), 8)
        self.assertEqual(len(study.SEEDS), len(set(study.SEEDS)))
        for index in range(16):
            utilities, tools = study.table(index)
            self.assertEqual(len(set(tools.values())), 4)
            for g, v in utilities.items():
                self.assertEqual(v.count(max(v)), 1)
                self.assertEqual(v[tools[g]], max(v))
        for world in study.WORLDS:
            labels = [study.truth(world, b) for b in study.CASES]
            self.assertEqual(Counter(labels), {"甲": 2, "乙": 2, "自力": 4})
            for b, label in zip(study.CASES, labels, strict=True):
                self.assertEqual(study.outcome(world, b), label)
                self.assertEqual(study.outcome(world, b, test=True), label)
                self.assertEqual(
                    study.outcome(world[::-1], b),
                    {"甲": "乙", "乙": "甲", "自力": "自力"}[label],
                )

    def test_generalization_requires_unseen_combinations(self):
        held = []
        for fold in range(4):
            train, test = study.split(fold)
            self.assertEqual(len(set(train)), 6)
            self.assertFalse(set(train) & set(test))
            self.assertEqual({b[0] for b in test}, {0, 1})
            held.extend(test)
            for world in study.WORLDS:
                good = study.history(world, fold, "true")
                shuffled = study.history(world, fold, "shuffled")
                hidden = study.history(world, fold, "hidden")
                self.assertEqual(set(good), set(train))
                self.assertCountEqual(good.values(), shuffled.values())
                self.assertNotEqual(good, shuffled)
                self.assertEqual(set(hidden.values()), {None})
                for b in test:
                    self.assertEqual(study.minimal(good, b), study.truth(world, b))
        self.assertCountEqual(held, study.CASES)

    def test_isolation_and_complete_paired_schedule(self):
        prompts = {}

        def train(key, body):
            self.assertNotIn(key, prompts)
            messages = body["messages"]
            self.assertEqual(len(messages), 1)
            prompts[key] = messages[0]["content"]
            return "私のメモ" + "あ" * 200, "length"

        notes = study.learn(train)
        self.assertEqual(len(prompts), 68)
        self.assertEqual(len(set(prompts.values())), 68)
        for prompt in prompts.values():
            self.assertNotIn("採用", prompt)
            self.assertNotIn("除外", prompt)
            self.assertNotIn("手順の仕様", prompt)
        requests = {}

        def choose(key, body):
            self.assertNotIn(key, requests)
            msg = body["messages"][0]["content"]
            requests[key] = msg
            self.assertEqual("成功" in msg, "/raw/" in key)
            self.assertEqual("失敗" in msg, "/raw/" in key)
            if "/raw/" in key:
                self.assertNotIn("私のメモ", msg)
                self.assertEqual(msg.count("／"), 21)
            self.assertEqual(len(body["messages"]), 1)
            if (
                not key.endswith("/direct")
                and "/supplied/" not in key
                and "/raw/" not in key
            ):
                self.assertIn("私のメモ", msg)
                self.assertNotIn("あ" * 141, msg)
            return json.dumps(body["format"]["enum"][0]), "stop"

        data = study.transfer(notes, choose)
        self.assertEqual(len(requests), 800)
        self.assertEqual(len(data["rows"]), 64)
        for mode in ("true", "hidden", "shuffled", "supplied", "raw"):
            self.assertEqual(data["summary"][mode]["accuracy"], 0.25)
        self.assertEqual(data["summary"]["minimal"]["accuracy"], 1)
        self.assertFalse(data["summary"]["advance"])
        for key, msg in requests.items():
            if key.endswith("/0"):
                self.assertEqual(
                    len(
                        {requests[key[:-1] + str(i)].splitlines()[-1] for i in range(3)}
                    ),
                    3,
                )

    def test_rejected_calls_are_scored_and_notes_are_frozen(self):
        notes = study.learn(lambda k, b: ("", "stop"))
        data = study.transfer(notes, lambda k, b: ('"自力"', "length"))
        self.assertEqual(data["summary"]["true"]["accuracy"], 0)
        for r in data["rows"]:
            self.assertEqual(r["scores"]["true"], r["scores"]["direct"])
        notes["notes"].clear()
        with self.assertRaisesRegex(ValueError, "memory"):
            study.transfer(notes, lambda k, b: self.fail("no calls on bad archive"))

    def test_restart_checks_prefix_and_trailing_bytes(self):
        model = Mock()
        model.request.return_value = dict(
            message=dict(content="メモ"),
            done_reason="stop",
            prompt_eval_count=5,
            eval_count=3,
        )
        log = io.StringIO()
        data = study.record(log, model, study.learn)
        model.reset_mock()
        prefix = "".join(log.getvalue().splitlines(True)[:-1])
        new = io.StringIO()
        self.assertEqual(study.record(new, model, study.learn, prefix), data)
        self.assertEqual(log.getvalue(), new.getvalue())
        model.request.assert_called_once()
        with self.assertRaisesRegex(ValueError, "unused"):
            study.record(io.StringIO(log.getvalue() + "!"), None, study.learn)
