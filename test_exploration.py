import json
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

from discovery import Recorder, canonical
from exploration import (
    CALIBRATION,
    BLOCKS,
    slate,
    signature,
    selection,
    arrangement,
    trial,
    summarize,
    calibrate,
)
from search_control import direction


class SearchTests(unittest.TestCase):
    def test_distinct_behavior_and_partition(self):
        self.assertFalse(set(CALIBRATION) & set(BLOCKS))
        self.assertEqual((len(CALIBRATION), len(BLOCKS)), (24, 48))
        for b in (CALIBRATION[0], BLOCKS[-1]):
            rules = slate(b)
            self.assertEqual(len(rules), 12)
            self.assertEqual(len({direction(canonical(b, r)) for r in rules}), 12)
            self.assertEqual(len({signature(b, r) for r in rules}), 12)

    def test_selection_and_exact_random(self):
        self.assertEqual(selection([1, 2, 1], (2, 0)), 2)
        self.assertEqual(selection([1, 2, 1], (2, 1)), 1)
        with self.assertRaises(ValueError):
            selection([1, 2], (1, 1))
        out = calibrate([1, 2, 1], [0.2, 0.6, 0.4], (0, 1))
        self.assertAlmostEqual(out["random"], (0.6 * 4 + 0.2 + 0.4) / 6)
        self.assertEqual(out["best"], 0.6)
        self.assertEqual(out["ranked"], 0.6)

    def test_equal_budget_and_paired_options(self):
        class Fake:
            def __init__(self):
                self.calls = {}

            def ask(self, key, seed, message, *, choices):
                self.calls[key] = (seed, message, choices)
                return choices[0]

        b = BLOCKS[0]
        f = Fake()
        result = trial(f, b)
        self.assertEqual(len(f.calls), 4)
        for step in (0, 1):
            real = f.calls[f"{b}/real/{step}"]
            sham = f.calls[f"{b}/scrambled/{step}"]
            self.assertEqual((real[0], real[2]), (sham[0], sham[2]))
            self.assertNotEqual(real[1], sham[1])
            self.assertEqual(len(real[2]), 12 - step)
        self.assertEqual(result["pairs"]["real"], result["pairs"]["scrambled"])
        for p in result["pairs"].values():
            self.assertEqual(len(set(p)), 2)
        self.assertEqual(len(set(arrangement(b, 0, range(12))[0].values())), 12)
        with self.assertRaises(ValueError):
            summarize([])

    def test_choices_replay_checks_schema_and_response(self):
        with TemporaryDirectory() as tmp:
            path = Path(tmp) / "log"
            path.touch()
            with Recorder(path, True) as reader:
                version = reader.version
            for choices, answer, ok in [
                (["X", "Y"], "X", True),
                (["Y", "X"], "X", False),
                (["X", "Y"], "Z", False),
            ]:
                path.write_text(
                    json.dumps(
                        dict(
                            model_version=version,
                            key="k",
                            seed=1,
                            prompt="p",
                            choices=["X", "Y"],
                            mode="choice",
                            response=answer,
                            input_tokens=2,
                            output_tokens=1,
                        )
                    )
                    + "\n"
                )
                with Recorder(path, True) as log:
                    if ok:
                        self.assertEqual(log.ask("k", 1, "p", choices=choices), answer)
                    else:
                        with self.assertRaises(ValueError):
                            log.ask("k", 1, "p", choices=choices)
