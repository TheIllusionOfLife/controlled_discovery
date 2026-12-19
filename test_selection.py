import io
import json
import unittest
from statistics import mean
from unittest.mock import Mock

import applicability as prior
import matching
import reuse
import selection as s


def perfect(key, body):
    fields = key.split("/")
    if "purpose" in fields:
        answer = "予測" if "learned" in fields else "識別"
    elif "direct" in fields:
        answer = "A"
    elif "goal" in fields:
        answer = {"predict": "予測", "separate": "識別"}.get(fields[3], "その他")
    else:
        target = {"predict": "二組と二鉱物", "separate": "それぞれの地層数"}.get(
            fields[3]
        )
        answer = "自力"
        if target:
            lines = body["messages"][0]["content"].splitlines()
            answer = next(line[0] for line in lines if target in line)
    return json.dumps(answer), "stop"


class SelectionTests(unittest.TestCase):
    def test_restricted_objectives(self):
        # The first three strata contain mineral one, two share a color.
        one, within = s.restricted(["00123", "01233"], "11100")
        self.assertEqual(one, [1.0, 1.0])
        self.assertEqual(within, [2 / 3, 1.0])
        self.assertEqual(s.restricted(["01201"], "11100")[0], [3 / 5])

    def test_disjoint_conflict_panels(self):
        rules = prior.library()
        seen = {tuple(reuse.panel(k, i)[0]) for k in rules for i in range(3)}
        for make in (prior.fresh, matching.panel):
            seen.update(tuple(make(k, i)[0]) for k in rules for i in range(4))
        for layout, rule in rules.items():
            for index in range(4):
                probes, targets, scores, tools = s.panel(layout, index, rule)
                self.assertNotIn(tuple(probes), seen)
                seen.add(tuple(probes))
                self.assertEqual(
                    set(scores),
                    {"predict", "separate", "one" if index % 2 == 0 else "within"},
                )
                winners = []
                for values in scores.values():
                    self.assertEqual(values.count(max(values)), 1)
                    winners.append(values.index(max(values)))
                self.assertEqual(len(set(winners)), 3)
                self.assertEqual(set(tools.values()), set(winners[:2]))
                self.assertEqual(
                    scores["one" if index % 2 == 0 else "within"],
                    s.restricted(probes, targets[0])[index % 2],
                )

    def test_missing_collision_and_unknown(self):
        self.assertEqual(s.route("予測", "予測", "識別"), "learned")
        self.assertEqual(s.route("識別", "予測", "識別"), "counter")
        self.assertEqual(s.route("識別", "識別", "予測"), "learned")
        self.assertEqual(s.route("予測", "予測", "予測"), "self")
        self.assertEqual(s.route("その他", "その他", "識別"), "self")
        self.assertIsNone(s.route(None, "予測", "識別"))
        self.assertIsNone(s.route("予測", None, "識別"))

    def test_separate_contexts_and_cyclic_display(self):
        prompts = {}

        def ask(key, body):
            self.assertEqual(body["options"]["num_ctx"], 2048)
            self.assertNotIn(key, prompts)
            prompts[key] = body["messages"][0]["content"]
            return perfect(key, body)

        result = s.run(ask)
        self.assertEqual(len(prompts), 450)
        self.assertEqual(len(result["rows"]), 60)
        self.assertEqual(sum("/purpose/" in k for k in prompts), 30)
        self.assertEqual(sum("/goal/" in k for k in prompts), 180)
        for key, prompt in prompts.items():
            self.assertEqual("鉱物1 " in prompt, "/purpose/" not in key)
            if "/free/" in key:
                self.assertEqual(prompt.count("保存手続き"), 2)
                self.assertNotIn("その他", prompt)
            elif "/purpose/" in key:
                self.assertEqual(prompt.count("保存手続き"), 1)
            else:
                self.assertNotIn("保存手続き", prompt)
            if key.endswith("/0"):
                options = [
                    prompts[key[:-1] + str(i)].splitlines()[-3:] for i in range(3)
                ]
                for column in zip(*options):
                    self.assertEqual(set(column), set(options[0]))
        for row in result["rows"]:
            self.assertEqual(row["free"], [row["truth"]] * 3)
            self.assertEqual(row["match"], [row["truth"]] * 27)
            for mode in ("match", "free", "fixed"):
                self.assertEqual(row["scores"][mode], row["scores"]["oracle"])
        self.assertFalse(result["summary"]["advantage"])

    def test_invalid_never_earns_rejection_credit(self):
        result = s.run(lambda k, b: ('"自力"', "length"))
        for row in result["rows"]:
            self.assertEqual(row["match"], [None] * 27)
            self.assertEqual(row["free"], [None] * 3)
            self.assertAlmostEqual(row["scores"]["match"], mean(row["utilities"]))
        for mode in ("match", "free", "fixed"):
            self.assertEqual(result["summary"][mode]["accuracy"], 0)
            self.assertFalse(result["summary"][mode]["passed"])

    def test_no_credit_for_always_declining_and_weight_each_route_equally(self):
        def abstain(key, body):
            if "/free/" in key:
                return '"自力"', "stop"
            return perfect(key, body)

        result = s.run(abstain)
        stats = result["summary"]
        self.assertAlmostEqual(stats["free"]["accuracy"], 1 / 3)
        self.assertEqual(stats["match"]["accuracy"], 1)
        self.assertFalse(stats["free"]["passed"])
        self.assertTrue(stats["advantage"])

    def test_verified_restart_and_trailing_records(self):
        model = Mock()
        model.request.return_value = dict(
            message=dict(content='"自力"'),
            done_reason="stop",
            prompt_eval_count=10,
            eval_count=4,
        )
        log = io.StringIO()
        expected = s.record(log, model)
        prefix = "".join(log.getvalue().splitlines(True)[:-1])
        model.reset_mock()
        self.assertEqual(s.record(io.StringIO(), model, prefix), expected)
        model.request.assert_called_once()
        with self.assertRaisesRegex(ValueError, "unused"):
            s.record(io.StringIO(log.getvalue() + prefix), None)

    def test_wording_and_formula_slot_vary_within_restricted_goals(self):
        result = s.run(perfect)
        for g in ("one", "within"):
            part = [r for r in result["rows"] if r["goal"] == g]
            self.assertEqual(len({(r["wording"], r["options"][0]) for r in part}), 4)

    def test_result_edits_do_not_change_later_runs(self):
        first = s.run(perfect)
        first["rows"][0]["utilities"][0] = -1
        first["rows"][0]["tools"]["learned"] = -1
        second = s.run(perfect)
        self.assertGreaterEqual(second["rows"][0]["utilities"][0], 0)
        self.assertGreaterEqual(second["rows"][0]["tools"]["learned"], 0)
