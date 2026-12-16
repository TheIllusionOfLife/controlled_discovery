import json
import unittest
from collections import Counter
from itertools import permutations
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import Mock, patch

from discovery import Recorder
from replication import MODEL, RUNTIME, VERSION


class ProgramTest(unittest.TestCase):
    @patch("discovery.Ollama")
    def test_program_requests_replay_only_with_same_language(self, backend):
        model = backend.return_value
        model.version, model.runtime = VERSION, RUNTIME
        model.request.return_value = dict(
            message=dict(content='"A+"'),
            done_reason="stop",
            prompt_eval_count=101,
            eval_count=5,
            total_duration=10,
        )
        with TemporaryDirectory() as tmp:
            path = Path(tmp) / "live"
            profile = (MODEL, VERSION, RUNTIME)
            for replay in [False, True]:
                with Recorder(path, replay, profile=profile) as log:
                    self.assertEqual(
                        log.ask("a", 2, "msg", programs=["A+", "B-"]), "A+"
                    )
            self.assertEqual(model.request.call_count, 1)
            req = model.request.call_args.args[1]
            self.assertEqual(req["format"], {"type": "string", "enum": ["A+", "B-"]})
            self.assertEqual(req["options"]["num_predict"], 32)
            with self.assertRaises(ValueError):
                with Recorder(path, True, profile=profile) as log:
                    log.ask("a", 2, "msg", programs=["B-", "A+"])
            row = json.loads(path.read_text())
            path.write_text(json.dumps(row | dict(response="C+")))
            with self.assertRaises(ValueError):
                with Recorder(path, True, profile=profile) as log:
                    log.ask("a", 2, "msg", programs=["A+", "B-"])


class SpecializationTest(unittest.TestCase):
    def test_physics_and_joint_necessity(self):
        import specialties as s

        self.assertEqual(set(s.order(b) for b in s.BLOCKS), set(permutations("ABCD")))
        for active in (False, True):
            for period in (2, 4):
                d = s.Device(active, period, 1)
                self.assertEqual(
                    d.output(0, 2) != d.output(1, 2), active and period == 2
                )
                self.assertEqual(d.clock(0) == d.clock(2), period == 2)
        for b in s.BLOCKS:
            c, t = s.oracle(b)
            tasks = s.mixed(b, "calibration", 24)
            self.assertEqual(len(set(m.readings for m in tasks)), 24)
            for m in tasks:
                self.assertEqual(len(s.matches(m.readings, c)), 2)
                self.assertEqual(len(s.matches(m.readings, t)), 2)
                self.assertEqual(
                    s.matches(m.readings, c) & s.matches(m.readings, t), {m.answer}
                )
            self.assertEqual(s.score(tasks, c), 0.5)
            self.assertEqual(s.score(tasks, t), 0.5)

    def test_pure_tables_are_yoked_and_evaluation_is_new(self):
        import specialties as s

        for b in s.BLOCKS:
            seen = set()
            for stage, n in (("first", 4), ("second", 4), ("evaluation", 32)):
                a, p = [s.pure(b, stage, n, f) for f in s.FIELDS]
                self.assertEqual([m.readings for m in a], [m.readings for m in p])
                for family, rule in zip((a, p), s.oracle(b), strict=True):
                    self.assertEqual(s.score(family, rule), 1)
                    self.assertEqual(
                        sorted(m.answer for m in family),
                        sorted(list(range(4)) * (n // 4)),
                    )
                seen.update(m.readings for m in a)
            self.assertEqual(len(seen), 40)

    def test_no_domain_labels_common_seed_and_persistent_methods(self):
        import specialties as s

        log = Mock()
        log.ask.return_value = "C-"
        with patch("specialties.mixed", side_effect=AssertionError("early access")):
            s.learn(log, s.BLOCKS[0])
        calls = log.ask.call_args_list
        self.assertEqual(len(calls), 9)
        self.assertEqual(len({c.args[1] for c in calls}), 2)
        self.assertEqual(
            sum(
                "C-" in c.args[2].split("Previous rule")[-1]
                and "Previous rule" in c.args[2]
                for c in calls
            ),
            4,
        )
        for c in calls:
            self.assertNotRegex(c.args[2].lower(), r"period|clock|causal|switch")
            self.assertEqual(set(c.kwargs["programs"]), set(s.RULES))

    def test_success_requires_both_specialists(self):
        import specialties as s

        good = {
            b: {f: dict(own=1, cross=0.25, blind=0.25, shuffled=0.25) for f in s.FIELDS}
            for b in s.BLOCKS
        }
        self.assertTrue(s.summarize(good)["passed"])
        for b in s.BLOCKS:
            good[b][s.FIELDS[0]]["cross"] = 1
        self.assertFalse(s.summarize(good)["passed"])
        good.pop(s.BLOCKS[0])
        with self.assertRaises(ValueError):
            s.summarize(good)


class ReadoutTests(unittest.TestCase):
    def test_prediction_table_has_no_answer_key_or_rule_scores(self):
        import specialties as s

        b = s.FRESH[0]
        options = list(reversed(s.RULES))
        self.assertTrue(set(s.FRESH).isdisjoint(s.BLOCKS))
        for f in s.FIELDS:
            tasks = s.pure(b, "first", 4, f)
            texts = [
                s.predictions(tasks, a, None, options)
                for a in ("trained", "blind", "shuffled")
            ]
            self.assertEqual(len({t.split("Observed sequence")[0] for t in texts}), 1)
            self.assertNotIn("Observed sequence", texts[1])
            for rule in options:
                digits = "".join(
                    str(min(s.matches(m.readings, rule)) + 1) for m in tasks
                )
                self.assertIn(f"{rule} predicts {digits}\n", texts[0])
            self.assertTrue(
                texts[0].endswith("".join(str(m.answer + 1) for m in tasks))
            )
            self.assertTrue(
                texts[2].endswith(
                    "".join(str(m.answer + 1) for m in tasks[1:] + tasks[:1])
                )
            )

    def test_same_seeds_and_enumeration_and_no_early_evaluation(self):
        import specialties as s

        log = Mock()
        log.ask.return_value = "D-"
        with patch("specialties.evaluate", side_effect=RuntimeError("frozen")):
            with self.assertRaisesRegex(RuntimeError, "frozen"):
                s.readout(log)
        calls = log.ask.call_args_list
        self.assertEqual(len(calls), 432)
        self.assertEqual(len(set(c.args[0] for c in calls)), 432)
        specs = Counter((c.args[1], tuple(c.kwargs["programs"])) for c in calls)
        self.assertEqual(Counter(specs.values()), {10: 24, 8: 24})

    def test_no_progress_without_joint_success_and_paired_uplift(self):
        import specialties as s

        def arm(x):
            return {
                b: {
                    f: dict(own=x, cross=0.25, blind=0.25, shuffled=0.25)
                    for f in s.FIELDS
                }
                for b in s.FRESH
            }

        self.assertTrue(s.decision(arm(0.5), arm(1), 12)["passed"])
        self.assertFalse(s.decision(arm(0.5), arm(1), 11)["passed"])
        self.assertFalse(s.decision(arm(1), arm(1), 24)["passed"])
