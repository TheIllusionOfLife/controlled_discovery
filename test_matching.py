import json
import unittest
from statistics import mean

import applicability as prior
import matching
import reuse


def perfect(key, body):
    fields = key.split("/")
    control = "counter" in fields
    predicts = "predict" in fields
    if "purpose" in fields:
        value = "識別" if control else "予測"
    elif "goal" in fields:
        value = "予測" if predicts else "識別"
    elif "direct" in fields:
        value = "A"
    elif "fit" in fields:
        value = "一致" if predicts != control else "不一致"
    else:
        value = "実行" if predicts != control else "自力"
    return json.dumps(value), "stop"


class MatchingTests(unittest.TestCase):
    def test_panels_are_new_and_both_procedures_have_unique_opposite_optima(self):
        seen = {tuple(reuse.panel(k, i)[0]) for k in reuse.LAYOUTS for i in range(3)}
        rules = prior.library()
        seen.update(tuple(prior.fresh(k, i)[0]) for k in rules for i in range(4))
        for k, rule in rules.items():
            for i in range(4):
                probes, targets = matching.panel(k, i)
                self.assertNotIn(tuple(probes), seen)
                seen.add(tuple(probes))
                scores, tools = matching.verify(k, rule, probes, targets)
                self.assertEqual(len(set(tools.values())), 2)
                for goal, name in [("predict", "learned"), ("separate", "counter")]:
                    self.assertEqual(tools[name], scores[goal].index(max(scores[goal])))

    def test_independent_names_and_shared_direct_answer(self):
        prompts = {}

        def ask(key, body):
            self.assertNotIn(key, prompts)
            prompts[key] = body["messages"][0]["content"]
            return perfect(key, body)

        result = matching.run(ask)
        self.assertEqual(len(prompts), 460)
        self.assertEqual(len(result["rows"]), 80)
        self.assertEqual(sum("/direct" in k for k in prompts), 40)
        self.assertEqual(sum("/goal/" in k for k in prompts), 80)
        self.assertEqual(sum("/purpose/" in k for k in prompts), 20)
        for key, msg in prompts.items():
            self.assertEqual(
                "保存手続き" in msg, "/goal/" not in key and "/direct" not in key
            )
            self.assertEqual("鉱物1 " in msg, "/purpose/" not in key)
            self.assertNotIn(prior.DOC, msg)
            if "/direct" not in key:
                labels = prior.PURPOSE
                if "/fit/" in key:
                    labels = prior.FIT
                if "/free/" in key:
                    labels = prior.WORDS
                self.assertTrue(msg.splitlines()[-2].startswith(labels[int(key[-1])]))
        for row in result["rows"]:
            self.assertEqual(row["direct"], 0)
            self.assertEqual(row["match"], [row["compatible"]] * 4)
            for mode in ("fit", "free", "match"):
                self.assertEqual(row["scores"][mode], row["scores"]["oracle"])
        for stats in result["summary"].values():
            self.assertEqual(stats["match"]["accuracy"], 1)
            self.assertEqual(stats["match"]["over_fit"], 0)
            self.assertFalse(stats["advance"])

    def test_cross_orders_instead_of_matching_positions(self):
        self.assertEqual(
            matching.agreement(["予測", "識別"], ["識別", "予測"]),
            [False, True, True, False],
        )
        self.assertEqual(
            matching.agreement([None, "予測"], [None, "識別"]),
            [None, None, None, False],
        )

    def test_invalid_does_not_count_as_correct_rejection(self):
        result = matching.run(lambda key, body: ('"一致"', "length"))
        for row in result["rows"]:
            self.assertAlmostEqual(row["scores"]["match"], mean(row["utilities"]))
            self.assertEqual(row["match"], [None] * 4)
        for stats in result["summary"].values():
            for mode in ("match", "fit", "free"):
                self.assertEqual(stats[mode]["accuracy"], 0)
                self.assertEqual(stats[mode]["rate"], 0)
            self.assertFalse(stats["advance"])

    def test_score_gate_requires_both_selectivity_and_improvement(self):
        def always_use(key, body):
            if "/fit/" in key:
                return '"一致"', "stop"
            if "/free/" in key:
                return '"実行"', "stop"
            return perfect(key, body)

        result = matching.run(always_use)
        for stats in result["summary"].values():
            self.assertEqual(stats["fit"]["accuracy"], 0.5)
            self.assertEqual(stats["match"]["over_fit"], 0.5)
            self.assertEqual(stats["match"]["rate"], 0.5)
            self.assertFalse(stats["free"]["selective"])
            self.assertEqual(stats["advance"], stats["match"]["selective"])

    def test_exactly_ten_points_at_boundary_and_low_headroom(self):
        rows = []
        for compatible in (True, False):
            for i in range(10):
                yes = compatible if i < 8 else not compatible
                joint = compatible if i < 7 else not compatible
                score = 0.72 if compatible else 0.69
                rows.append(
                    dict(
                        compatible=compatible,
                        match=[yes],
                        fit=[joint],
                        free=[joint],
                        scores=dict(
                            direct=0.70,
                            match=score,
                            fit=score,
                            free=score,
                            forced=score,
                            oracle=0.725 if compatible else 0.70,
                        ),
                    )
                )
        self.assertTrue(matching.summarize(rows)["advance"])
        for row in rows:
            if row["compatible"]:
                row["scores"].update(oracle=0.719, match=0.7152)
        stats = matching.summarize(rows)
        self.assertFalse(stats["advance"])
        self.assertFalse(stats["headroom"])

    def test_resume_consumes_a_verified_prefix_and_rejects_trailing_calls(self):
        import io
        from unittest.mock import Mock

        model = Mock()
        model.request.return_value = {
            "message": {"content": '"予測"'},
            "done_reason": "stop",
            "prompt_eval_count": 80,
            "eval_count": 4,
        }
        full = io.StringIO()
        expected = matching.record(full, model)
        saved = full.getvalue()
        model.reset_mock()
        dest = io.StringIO()
        result = matching.record(dest, model, "".join(saved.splitlines(True)[:-1]))
        model.request.assert_called_once()
        self.assertEqual(dest.getvalue(), saved)
        self.assertEqual(result, expected)
        with self.assertRaisesRegex(ValueError, "unused"):
            matching.record(io.StringIO(saved + saved), None)
        with self.assertRaisesRegex(ValueError, "mismatch"):
            matching.record(
                io.StringIO(), model, saved.replace("matching31", "wrong", 1)
            )
        model.request.assert_called_once()
