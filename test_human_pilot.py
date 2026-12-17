import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import Mock


class HumanPilotTests(unittest.TestCase):
    def test_prediction_utility_including_inverse_and_multiple_targets(self):
        import human_pilot as h

        tests = ("1100", "0011", "1010", "1000")
        self.assertEqual(h.values((tests, ("1100",))), [1, 1, 0.5, 0.75])
        self.assertEqual(h.values((tests, ("1100", "1010"))), [0.75] * 4)

    def test_exposure_uses_largest_regret_and_no_target_access(self):
        import human_pilot as h

        log = Mock()
        log.ask.side_effect = (
            lambda key, seed, msg, **kw: "A" if "programs" in kw else "note"
        )
        record = h.begin(log)
        trials = record["trials"]
        self.assertEqual(len(trials), 4)
        self.assertEqual(record["focus"], max(range(4), key=lambda i: trials[i]["gap"]))
        self.assertEqual(record["question"], "note")
        self.assertEqual(log.ask.call_count, 6)
        self.assertEqual(len({x.args[0] for x in log.ask.call_args_list}), 6)
        self.assertTrue(all("test/" not in x.args[0] for x in log.ask.call_args_list))

    def test_no_reply_no_transfer_and_only_revised_method_reaches_test(self):
        import human_pilot as h

        log = Mock()

        def answer(key, seed, msg, **kw):
            if "programs" in kw:
                return "B" if "changed" in msg else "A"
            if key == "revision/advice":
                return "changed"
            return "unchanged"

        log.ask.side_effect = answer
        start = h.begin(log)
        with self.assertRaises(ValueError):
            h.finish(log, start, "  ")
        log.reset_mock()
        result = h.finish(log, start, "private-canary")
        self.assertEqual(len(result["cases"]), 24)
        self.assertEqual(result["summary"]["reflection"]["changed"], 0)
        self.assertEqual(result["summary"]["advice"]["changed"], 24)
        calls = log.ask.call_args_list
        self.assertEqual(
            {x.args[0] for x in calls[:2]}, {"revision/reflection", "revision/advice"}
        )
        self.assertEqual(
            [x.args[0] for x in calls if "private-canary" in x.args[2]],
            ["revision/advice"],
        )
        self.assertEqual(len(calls), 74)
        for i in range(2, 74, 3):
            block = calls[i : i + 3]
            self.assertEqual(len({x.args[1] for x in block}), 1)
            self.assertEqual(len({x.args[2].split("方針：")[0] for x in block}), 1)

    def test_private_directory_replay_and_no_overwrite(self):
        import human_pilot as h

        with tempfile.TemporaryDirectory() as root:
            p = Path(root) / "trial"
            p.mkdir()
            h.save(p, "state", {"a": 1})
            self.assertEqual(json.loads((p / "state.json").read_text()), {"a": 1})
            self.assertEqual((p / "state.json").stat().st_mode & 0o077, 0)
            with self.assertRaises(FileExistsError):
                h.save(p, "state", {})
            with self.assertRaises(ValueError):
                h.session_path("../escape")
