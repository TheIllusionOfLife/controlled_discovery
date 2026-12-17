import json
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

from discovery import Recorder
from replication import MODEL, RUNTIME, VERSION


class SeriesTest(unittest.TestCase):
    def setUp(self):
        directory = TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.path = Path(directory.name) / "trace.jsonl"
        self.profile = (MODEL, VERSION, RUNTIME)

    @patch("discovery.Ollama")
    def test_pinned_requests_and_strict_replay(self, backend):
        model = backend.return_value
        model.version, model.runtime = VERSION, RUNTIME
        model.request.return_value = dict(
            message=dict(content="[1,0,-3,2]"),
            done_reason="stop",
            prompt_eval_count=40,
            eval_count=10,
            total_duration=123,
        )
        for replay in (False, True):
            with Recorder(self.path, replay, profile=self.profile) as log:
                self.assertEqual(log.ask("k", 42, "prompt"), (1, 0, -3, 2))
        backend.assert_called_once_with(18473, MODEL)
        self.assertEqual(model.request.call_args.args[1]["model"], MODEL)
        with self.assertRaisesRegex(ValueError, "mismatch"):
            with Recorder(self.path, True) as log:
                log.ask("k", 42, "prompt")
        row = json.loads(self.path.read_text())
        for field in ("runtime", "model_version"):
            self.path.write_text(json.dumps(row | {field: "other"}))
            with self.assertRaisesRegex(ValueError, "mismatch"):
                with Recorder(self.path, True, profile=self.profile) as log:
                    log.ask("k", 42, "prompt")

    @patch("discovery.Ollama")
    def test_wrong_backend_stops_before_recording(self, backend):
        for version, runtime in [(VERSION, "other"), ("other", RUNTIME)]:
            backend.return_value.version, backend.return_value.runtime = (
                version,
                runtime,
            )
            with self.assertRaises(ValueError):
                Recorder(self.path, False, profile=self.profile)
            self.assertFalse(self.path.exists())

    @patch("discovery.Ollama")
    def test_resume_validates_and_copies_prefix_without_resampling(self, backend):
        model = backend.return_value
        model.version, model.runtime = VERSION, RUNTIME
        model.request.return_value = dict(
            message=dict(content="[1,0,-3,2]"),
            done_reason="stop",
            prompt_eval_count=40,
            eval_count=10,
            total_duration=123,
        )
        with Recorder(self.path, False, profile=self.profile) as log:
            log.ask("k", 42, "prompt")
        with self.assertRaisesRegex(ValueError, "mismatch"):
            with Recorder(
                self.path.with_suffix(".bad"),
                False,
                profile=self.profile,
                resume=self.path,
            ) as log:
                log.ask("k", 42, "changed")
        dest = self.path.with_suffix(".new")
        with Recorder(dest, False, profile=self.profile, resume=self.path) as log:
            log.ask("k", 42, "prompt")
            log.ask("k2", 43, "next")
            self.assertEqual(log.calls, 2)
            self.assertEqual(log.tokens, [80, 20])
        self.assertEqual(model.request.call_count, 2)
        self.assertTrue(dest.read_bytes().startswith(self.path.read_bytes()))
        self.assertEqual(len(dest.read_text().splitlines()), 2)
        with self.assertRaisesRegex(ValueError, "trailing"):
            with Recorder(
                self.path.with_suffix(".short"),
                False,
                profile=self.profile,
                resume=dest,
            ) as log:
                log.ask("k", 42, "prompt")

    @patch("discovery.Ollama")
    def test_local_port_preserves_identity_checks(self, backend):
        backend.return_value.version = "wrong"
        backend.return_value.runtime = RUNTIME
        with self.assertRaisesRegex(ValueError, "digest"):
            Recorder(self.path, False, profile=self.profile, port=11486)
        backend.assert_called_once_with(11486, MODEL)

    def test_growth_and_longitudinal_use_frozen_designs(self):
        import growth
        import longitudinal
        from series26 import STUDIES

        self.assertIs(STUDIES["growth"], growth.study)
        self.assertIs(STUDIES["longitudinal"], longitudinal.study)

    def test_peer_design_is_unchanged(self):
        import peers
        from series26 import STUDIES

        self.assertIs(STUDIES["peers"], peers.study)
