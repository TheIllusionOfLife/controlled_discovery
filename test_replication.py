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
