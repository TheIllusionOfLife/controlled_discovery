import io
import json
import unittest
from unittest.mock import patch

from replication import ReplicationModel, VERSION


class ReplicationTests(unittest.TestCase):
    def run_call(self, content, choices="AB", reason="length", count=8, tokens=127):
        response = dict(
            message=dict(content=content),
            done=True,
            done_reason=reason,
            eval_count=count,
            prompt_eval_count=tokens,
            total_duration=5,
        )
        tags = dict(models=[dict(name="gemma4:26b", digest=VERSION)])
        log = io.StringIO()
        with patch(
            "replication.Ollama.request",
            side_effect=[tags, dict(version="0.22.1"), response],
        ) as request:
            model = ReplicationModel(log)
            value, usage = model.call("prompt", 1, choices)
            self.assertEqual(
                request.call_args.args[1]["options"]["num_predict"],
                8 if choices else 160,
            )
            self.assertEqual(usage["output_tokens"], count)
        return value, log.getvalue()

    def test_complete_choice_plus_whitespace_at_limit_is_recorded(self):
        raw = '"B"\n\n  \t  \t'
        value, log = self.run_call(raw)
        self.assertEqual(value, "B")
        self.assertEqual(json.loads(log), dict(call=1, content=raw))
        self.assertEqual(self.run_call('"A"', reason="stop", count=3), ("A", ""))

    def test_reject_invalid_choices_truncated_prose_and_over_budget_inputs(self):
        for content in ['"B', '"B" "A"', '"C"', "null", '"AB"', '"B" x']:
            with self.subTest(content=content), self.assertRaises(ValueError):
                self.run_call(content)
        with self.assertRaises(RuntimeError):
            self.run_call('"B"', choices=None, count=160)
        with self.assertRaises(RuntimeError):
            self.run_call('"B"', tokens=3900)
        with self.assertRaises(RuntimeError):
            self.run_call('"B"', count=9)

    def test_refuse_unpinned_model(self):
        tags = dict(models=[dict(name="gemma4:26b", digest="other")])
        with patch(
            "replication.Ollama.request", side_effect=[tags, dict(version="0.22.1")]
        ):
            with self.assertRaises(ValueError):
                ReplicationModel(io.StringIO())


class FollowupTests(unittest.TestCase):
    def test_fresh_and_replayed_followups_pin_model_and_requests(self):
        import tempfile
        from pathlib import Path
        from unittest.mock import Mock

        import calibration
        import procedures

        for run, total in [(calibration.run, 192), (procedures.collect, 96)]:
            with self.subTest(run=run), tempfile.TemporaryDirectory() as tmp:
                path = Path(tmp) / "records.jsonl"
                model = Mock(version=VERSION)
                model.call.side_effect = lambda prompt, seed, choices: (
                    choices[0] if choices else "x*y",
                    {},
                )
                kwargs = dict(version=VERSION)
                with self.assertRaises(ValueError):
                    run(path, False, provider=Mock(version="wrong"), **kwargs)
                live = run(path, False, provider=model, **kwargs)
                self.assertEqual(model.call.call_count, total)
                self.assertEqual(live, run(path, True, **kwargs))
                with self.assertRaises(ValueError):
                    run(path, True)
                path.write_text(
                    path.read_text().replace('"prompt": "', '"prompt": "changed', 1)
                )
                with self.assertRaises(ValueError):
                    run(path, True, **kwargs)

    def test_audit_links_raw_strings_to_the_exact_choice_and_budget(self):
        from replication import verify_lengths

        calls = [dict(choice="B", output_tokens=8), dict(choice="A", output_tokens=4)]
        raw = dict(call=1, content='"B" \n ')
        self.assertEqual(verify_lengths(calls, [raw]), 1)
        for rows in [
            [raw, raw],
            [raw | dict(call=0)],
            [raw | dict(call=3)],
            [raw | dict(content='"A"')],
            [dict(call=2, content='"A"')],
        ]:
            with self.assertRaises(ValueError):
                verify_lengths(calls, rows)


class MechanismTests(unittest.TestCase):
    def test_development_pairs_match_task_episode_and_arm(self):
        from replication import development

        rows = [
            dict(
                event="commit",
                stage="development",
                seed=100,
                episode=1,
                condition=arm,
                task_id="development/1",
                purpose=purpose,
                probe=letter,
            )
            for arm in ("solo", "shared")
            for purpose in ("incumbent", "candidate")
            for letter in ("AB" if purpose == "incumbent" or arm == "shared" else "AC")
        ]
        rows.append(dict(event="commit", stage="test"))
        self.assertEqual(
            development(rows), dict(first=0, either=1, unordered=1, total=2)
        )
        rows[1]["episode"] = 2
        with self.assertRaises(ValueError):
            development(rows)

    def test_display_intervention_holds_label_and_schema_constant(self):
        import calibration
        from replication import display_effect

        cases = calibration.cases()
        by_position = [row | dict(choice=row["display"][0]) for row in cases]
        by_content = [row | dict(choice=row["best"]) for row in cases]
        self.assertEqual(
            display_effect(by_position),
            dict(first_displayed=192, switched=96, schema_switched=0, pairs=96),
        )
        self.assertEqual(
            display_effect(by_content),
            dict(first_displayed=24, switched=0, schema_switched=0, pairs=96),
        )
        schema = [row | dict(choice="A" if row["layout"] & 4 else "B") for row in cases]
        self.assertEqual(display_effect(schema)["schema_switched"], 96)
        self.assertEqual(display_effect(schema)["switched"], 0)

    def test_all_law_sensitivity_uses_supplied_formulas(self):
        import sensitivity
        from procedures import ARMS, BLOCKS

        data = dict(
            trajectories=[
                dict(arm=arm, block=b, rule="x*y")
                for b in range(BLOCKS)
                for arm in ARMS
            ]
        )
        result = sensitivity.analyze(data)
        self.assertEqual(result["solo"], result["balanced"])


class FormulaBudgetTests(unittest.TestCase):
    def test_unfinished_formula_is_invalid_and_raw_output_is_retained(self):
        from replication import FormulaModel

        tags = dict(models=[dict(name="gemma4:26b", digest=VERSION)])
        capped = dict(
            message=dict(content="x * y +"),
            done=True,
            done_reason="length",
            eval_count=160,
            prompt_eval_count=251,
            total_duration=5,
        )
        complete = capped | dict(
            message=dict(content="x*y"), done_reason="stop", eval_count=4
        )
        with patch(
            "replication.Ollama.request",
            side_effect=[tags, dict(version="0.22.1"), capped, complete],
        ):
            model = FormulaModel()
            rule, usage = model.call("prompt", 1, None)
            self.assertEqual(rule, "")
            self.assertEqual(usage["truncated_response"], "x * y +")
            self.assertEqual(usage["output_tokens"], 160)
            rule, usage = model.call("prompt", 2, None)
            self.assertEqual(rule, "x*y")
            self.assertNotIn("truncated_response", usage)

    def test_replay_rejects_a_scored_truncation_or_wrong_budget(self):
        from replication import check_truncations

        row = dict(
            response="", truncated_response="x +", role="rule", output_tokens=160
        )
        self.assertEqual(check_truncations([row]), 1)
        for bad in [
            dict(output_tokens=159),
            dict(response="x"),
            dict(role="suggestion"),
        ]:
            with self.assertRaises(ValueError):
                check_truncations([row | bad])


class RuleDiagnosticsTests(unittest.TestCase):
    def test_balance_requires_the_same_ordering_and_ties_for_every_total(self):
        from replication import ranks_by_balance

        for rule in ["x*y", "x+y-abs(x-y)", "min(x,y)+min(x+y,6)"]:
            self.assertTrue(ranks_by_balance(rule))
        for rule in ["", "x+y", "x-y", "x*(y+1)", "min(x,y,1)", "min(min(x,y),3)"]:
            self.assertFalse(ranks_by_balance(rule))

    def test_decomposition_keeps_invalid_pairs_in_overall_estimate(self):
        from replication import feedback_diagnostics

        rows = [
            dict(block=b, arm=arm, rule=rule, bits=bits, valid=bool(rule))
            for b, arm, rule, bits in [
                (0, "blind", "x-y", 1.0),
                (0, "solo", "x*y", 1.5),
                (1, "blind", "", 1.25),
                (1, "solo", "x+y", 1.5),
            ]
        ]
        result = feedback_diagnostics(rows)
        self.assertEqual(result["balanced_blocks"], {"solo": [0], "blind": []})
        self.assertEqual(result["balanced_contribution"], 0.25)
        self.assertEqual(result["both_valid"], 1)
        self.assertEqual(result["both_valid_delta"], 0.5)
