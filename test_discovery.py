import unittest
from dataclasses import replace
from statistics import mean
from tempfile import TemporaryDirectory
from pathlib import Path

from benchmark import play
from discovery import (
    cells,
    layout,
    choose,
    held,
    measure,
    panel,
    examples,
    render,
    reversal,
    accuracy,
    compare,
    parse,
    Recorder,
    practice,
)


class TargetTests(unittest.TestCase):
    def test_sensors_are_pair_counts_without_the_answer(self):
        laws = ("0" * 16, "0" * 8 + "1" * 8, "1" * 16)
        self.assertEqual(cells(laws, 0), (0, 8, 8, 8))
        t = held(1, 0)
        self.assertEqual(
            measure(t, (1, 2, 3, 4)),
            measure(replace(t, answer=(t.answer + 1) % 8), (1, 2, 3, 4)),
        )
        self.assertEqual(sum(cells(t.laws, 1)), 224)
        self.assertEqual(sorted(layout(8)), [0, 1, 2, 3])
        self.assertEqual(len({layout(b) for b in range(24)}), 24)

    def test_structural_separation_and_reproducible_panels(self):
        ts = panel(1101)
        self.assertEqual(ts, panel(1101))
        self.assertNotEqual(ts, panel(1102))
        self.assertEqual(len(ts), 16)
        self.assertEqual(len({t.family for t in ts}), 2)
        for t in ts:
            self.assertNotIn(
                t.family,
                ("threshold", "interval", "circuit", "quadratic", "modular", "parity"),
            )
            self.assertEqual(len({r[:8] for r in t.laws}), 8)
            self.assertEqual(len({r[8:] for r in t.laws}), 8)
        self.assertEqual(len({practice(1, e, 0).family for e in range(3)}), 3)

    def test_expected_accuracy_matches_v1_for_every_law(self):
        for t in panel(1102)[:4]:
            for w in ((0, 0, 0, 0), (2, 1, -1, -2)):

                def trial(i):
                    alive = list(t.laws)

                    def observe(event):
                        if event["event"] == "observe":
                            k = ord(event["probe"]) - 65
                            alive[:] = [r for r in alive if r[k] == event["outcome"]]

                    return play(
                        replace(t, answer=i),
                        lambda m: chr(
                            65 + choose(tuple(alive), tuple(ord(k) - 65 for k in m), w)
                        ),
                        observe,
                    )["score"]

                self.assertEqual(measure(t, w), mean(map(trial, range(8))))

    def test_transfer_responds_to_target_swap(self):
        self.assertEqual(reversal((0, 0, 0, 0)), 0)
        self.assertEqual(reversal((0, 0, 0, 1)), 1)
        self.assertEqual(reversal((0, 0, 1, 0)), 0)
        self.assertGreater(
            accuracy(panel(1111), "greedy"), accuracy(panel(1111), (0, 0, 0, 0))
        )

    def test_no_feedback_or_shuffled_outcome(self):
        rows = examples(21, 0, 0)
        self.assertEqual(rows, examples(21, 0, 0))
        self.assertNotEqual(rows, examples(21, 0, 1))
        seen = render(rows, "real")
        self.assertNotEqual(seen, render(rows, "shuffled"))
        self.assertNotIn("reward=", render(rows, "blind"))
        self.assertEqual(
            sorted(line.split("reward=")[1] for line in seen.splitlines()),
            sorted(
                line.split("reward=")[1]
                for line in render(rows, "shuffled").splitlines()
            ),
        )
        self.assertNotIn("target", seen)

    def test_weight_validation(self):
        self.assertEqual(parse("[1,0,-1,2]"), (1, 0, -1, 2))
        for bad in ("[true,0,0,0]", "[1,2,3]", "[0,0,0,8]", "garbage"):
            with self.assertRaises(ValueError):
                parse(bad)

    def test_unpaired_analysis_rejected(self):
        with self.assertRaises(ValueError):
            compare({1: 0, 2: 1}, {2: 1})
        self.assertEqual(compare({1: 1, 2: 1}, {2: 0, 1: 0})["low"], 1)

    def test_recording_rejects_missing_and_extra_calls(self):
        with TemporaryDirectory() as tmp:
            file = Path(tmp) / "data"
            file.write_text("")
            with self.assertRaises(ValueError):
                with Recorder(file, True) as log:
                    log.ask("a", 123, "hello")
            file.write_text("{}\n")
            with self.assertRaises(ValueError):
                with Recorder(file, True):
                    pass


class ReferenceTests(unittest.TestCase):
    def test_fixed_linear_reference_can_use_target_disagreement(self):
        from discovery import WITHIN, reference_check

        self.assertEqual(reversal(WITHIN), 1)
        t = held(11, 1)

        def mismatches(k):
            return sum(
                sum(a != b for a, b in zip(left[8:], right[8:], strict=True))
                for i, left in enumerate(t.laws)
                for right in t.laws[i + 1 :]
                if left[k] == right[k]
            )

        self.assertEqual(
            choose(t.laws, tuple(range(8)), WITHIN), min(range(8), key=mismatches)
        )
        result = reference_check([11, 12])
        self.assertGreater(result["aligned"], result["shuffled"])
