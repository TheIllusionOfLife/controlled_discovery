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
