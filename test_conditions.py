import io
import json
import unittest
from collections import Counter
from itertools import product
from unittest.mock import Mock

import applicability
import conditions as c
import matching
import reuse
import selection


def perfect(key, body):
    bits = tuple(map(int, key.split("/")[3]))
    goal = c.objective(*bits)
    mode = key.split("/")[4]
    if mode == "free":
        marker = {"predict": "二組と二鉱物", "separate": "それぞれの地層数"}.get(goal)
        lines = body["messages"][0]["content"].splitlines()[-3:]
        value = next(line[0] for line in lines if marker in line) if marker else "自力"
    elif mode == "flat":
        value = {"predict": "予測", "separate": "識別"}.get(goal, "その他")
    elif mode == "direct":
        value = "A"
    else:
        i = ("objective", "target", "population").index(mode)
        value = body["format"]["enum"][bits[i]]
    return json.dumps(value), "stop"


class ConditionTests(unittest.TestCase):
    def test_factorial_minimal_pairs_and_opposite_word_orders(self):
        for style in (0, 1):
            texts = []
            for o, t, p in product(range(2), repeat=3):
                words = c.instruction(style, o, t, p)
                texts.append(words)
                self.assertEqual(selection.keyword(words), "self")
                truth = (
                    ("separate" if p == 0 else "within")
                    if o
                    else ("predict" if t == 0 else "one")
                )
                self.assertEqual(c.objective(o, t, p), truth)
                self.assertEqual(c.parse(words), truth)
            self.assertEqual(len(set(texts)), 8)
            self.assertTrue(all(Counter(x) == Counter(texts[0]) for x in texts))

    def test_only_relevant_field_required_and_no_implicit_abstention(self):
        self.assertEqual(c.decide(0, 0, None), "learned")
        self.assertEqual(c.decide(1, None, 0), "counter")
        self.assertEqual(c.decide(1, 0, 1), "self")
        self.assertEqual(c.decide(0, 1, 0), "self")
        self.assertIsNone(c.decide(0, None, 0))
        self.assertIsNone(c.decide(1, 1, None))
        self.assertIsNone(c.decide(None, 1, 1))

    def test_fresh_and_both_restrictions_change_optimal_instrument(self):
        seen = set()
        for k, r in applicability.library().items():
            for make in (applicability.fresh, matching.panel):
                seen.update(tuple(make(k, i)[0]) for i in range(4))
            seen.update(tuple(reuse.panel(k, i)[0]) for i in range(3))
            seen.update(tuple(selection.panel(k, i, r)[0]) for i in range(4))
        for k, r in applicability.library().items():
            for i in range(2):
                probes, targets, scores, tools = c.panel(k, i, r)
                self.assertNotIn(tuple(probes), seen)
                seen.add(tuple(probes))
                self.assertEqual(len(set(tools.values())), 2)
                for g in ("one", "within"):
                    values = scores[g]
                    self.assertEqual(values.count(max(values)), 1)
                    self.assertNotIn(values.index(max(values)), tools.values())
                self.assertEqual(
                    (scores["one"], scores["within"]),
                    selection.restricted(probes, targets[0]),
                )

    def test_matched_prompts_actions_and_equal_weighting(self):
        calls = {}

        def ask(key, body):
            self.assertNotIn(key, calls)
            self.assertEqual(body["options"]["num_ctx"], 2048)
            calls[key] = body
            return perfect(key, body)

        data = c.run(ask)
        self.assertEqual(len(calls), 1040)
        self.assertEqual(len(data["rows"]), 80)
        for key, body in calls.items():
            text = body["messages"][0]["content"]
            self.assertEqual(text.count("保存手続き"), 2 if "/free/" in key else 0)
            self.assertEqual(text.count("鉱物1 "), 1)
            if key.endswith("/0"):
                alt = calls[key[:-1] + "1"]
                self.assertEqual(alt["options"], body["options"])
                self.assertEqual(alt["format"], body["format"])
                self.assertNotEqual(alt["messages"], body["messages"])
        for row in data["rows"]:
            answer = selection.TRUTH[row["goal"]]
            self.assertEqual(row["fields"], [answer] * 8)
            for mode in ("flat", "free", "fields"):
                self.assertEqual(row["scores"][mode], row["scores"]["oracle"])
        stats = data["summary"]
        self.assertEqual(stats["keyword"]["accuracy"], 0.5)
        self.assertAlmostEqual(stats["keyword"]["balanced"], 1 / 3)
        self.assertEqual(stats["fields"]["accuracy"], 1)
        self.assertFalse(stats["advantage"])

    def test_invalid_is_not_a_correct_rejection(self):
        data = c.run(lambda k, b: ('"自力"', "length"))
        for mode in ("flat", "free", "fields"):
            self.assertEqual(data["summary"][mode]["accuracy"], 0)
            self.assertFalse(data["summary"][mode]["passed"])
            for r in data["rows"]:
                self.assertEqual(r["scores"][mode], r["scores"]["direct"])

    def test_resume_preserves_requests(self):
        model = Mock()
        model.request.return_value = dict(
            message=dict(content='"自力"'),
            done_reason="stop",
            prompt_eval_count=100,
            eval_count=4,
        )
        log = io.StringIO()
        result = c.record(log, model)
        model.reset_mock()
        dest = io.StringIO()
        self.assertEqual(
            c.record(dest, model, "".join(log.getvalue().splitlines(True)[:-1])), result
        )
        self.assertEqual(dest.getvalue(), log.getvalue())
        model.request.assert_called_once()
        with self.assertRaisesRegex(ValueError, "unused"):
            c.record(io.StringIO(log.getvalue() + "extra"), None)
