import unittest
from unittest.mock import patch
from collections import Counter
from itertools import permutations

from aggregate import layout
from inquiry import BUDGET, GOALS
from uncertainty import (
    ARMS,
    BLOCKS,
    CALIBRATION,
    SCENARIOS,
    errors,
    investigate,
    select_query,
    freeze,
    study,
    summarize,
    recovered,
)


class NoiseTests(unittest.TestCase):
    def test_separate_blocks_and_paired_noise(self):
        self.assertGreater(min(CALIBRATION), 1967)
        self.assertFalse(set(CALIBRATION) & set(BLOCKS))
        self.assertEqual(
            Counter(map(layout, BLOCKS)), {p: 2 for p in permutations(range(4))}
        )
        self.assertEqual(len(BLOCKS), 48)
        self.assertEqual(BUDGET, 4)
        for b in CALIBRATION:
            for g in GOALS:
                tapes = errors(b, g)
                self.assertEqual(tapes, errors(b, g))
                self.assertEqual(tapes["clean"], [0] * 4)
                self.assertIn(tapes["shock"], [[1, 0, 0, 0], [-1, 0, 0, 0]])
                self.assertEqual(len(tapes["noise"]), 4)
        self.assertTrue(
            any(any(errors(b, g)["noise"]) for b in CALIBRATION for g in GOALS)
        )

    def test_revival_and_never_empty_baseline(self):
        # The misleading first reward fits rule 0 alone. Later rewards support 1.
        matrix = [[1, 0], [0, 2], [0, 3], [0, 4]]

        def run(method):
            calls = []

            def reveal(k):
                calls.append(k)
                return [1, 2, 3, 4][k]

            result = investigate(
                matrix, [0, 1], list(range(4)), reveal, method, list(range(4))
            )
            self.assertEqual(calls, [0, 1, 2, 3])
            return result

        hard = run("hard")
        self.assertEqual([s["winner"] for s in hard], [0] * 4)
        self.assertEqual([s["contradiction"] for s in hard], [False, True, True, True])
        soft = run("soft")
        self.assertEqual([s["winner"] for s in soft], [0, 1, 1, 1])
        self.assertEqual([s["winner"] for s in run("votes")], [0, 0, 1, 1])
        self.assertAlmostEqual(soft[0]["confidence"], 7 / 8)
        self.assertAlmostEqual(soft[1]["confidence"], 7 / 8)
        self.assertAlmostEqual(soft[-1]["confidence"], 7**8 / (7**8 + 1))

    def test_small_posterior_can_return(self):
        matrix = [[0, 1000], [1001, 0], [0, 0], [0, 0]]
        steps = investigate(
            matrix, [0, 1], list(range(4)), lambda k: 0, "soft", [0, 1, 2, 3]
        )
        self.assertEqual(steps[1]["winner"], 1)
        self.assertAlmostEqual(steps[1]["confidence"], 7 / 8)

    def test_query_uses_only_surviving_weight_and_tie_priority(self):
        matrix = [[0, 0, 1, 1], [0, 1, 0, 0]]
        self.assertEqual(select_query(matrix, [1, 1, 1, 1], [0, 1]), 0)
        self.assertEqual(select_query(matrix, [7, 7, 1, 1], [0, 1]), 1)
        self.assertEqual(select_query(matrix, [1, 0, 0, 0], [1, 0]), 1)

    def test_recovery_requires_reversing_a_real_mistake(self):
        self.assertTrue(recovered(0.5, 1.0, False))
        for args in [(1.0, 1.0, False), (0.0, 0.5, False), (0.0, 1.0, True)]:
            self.assertFalse(recovered(*args))

    def test_all_comparisons_share_noise_and_plans(self):
        row = freeze(CALIBRATION[0])
        for g in GOALS:
            for scenario in SCENARIOS:
                data = row["runs"][scenario][g]
                self.assertEqual(set(data), set(ARMS))
                for a, trace in data.items():
                    self.assertEqual(len(set(s["query"] for s in trace)), 4)
                    self.assertEqual(
                        [s["observed"] - s["truth"] for s in trace],
                        row["noise"][g][scenario],
                    )
                for a in (
                    "hard_planned",
                    "votes_planned",
                    "soft_planned",
                    "soft_random",
                    "hard_random",
                ):
                    ref = row["runs"]["clean"][GOALS[0]]["soft_" + a.split("_")[-1]]
                    self.assertEqual(
                        [s["query"] for s in data[a]], [s["query"] for s in ref]
                    )
                self.assertEqual(
                    data["soft_active"][0]["query"], data["hard_active"][0]["query"]
                )
                self.assertEqual(
                    data["soft_active"][0]["query"], data["soft_planned"][0]["query"]
                )
            for policy in ("planned", "random"):
                traces = row["runs"]["clean"][g]
                self.assertEqual(
                    [s["winner"] for s in traces["soft_" + policy]],
                    [s["winner"] for s in traces["hard_" + policy]],
                )

    def test_freeze_all_before_evaluation(self):
        events = []
        with (
            patch("uncertainty.freeze", side_effect=lambda b: events.append("fit")),
            patch(
                "uncertainty.assess", side_effect=lambda row, g: events.append("test")
            ),
            patch("uncertainty.summarize", return_value={}),
        ):
            study(False)
        self.assertEqual(events, ["fit"] * 48 + ["test"] * 48)
        with self.assertRaises(ValueError):
            summarize([], BLOCKS)

    def test_stress_changes_size_only_and_retains_smaller_errors(self):
        self.assertEqual(set(SCENARIOS), {"clean", "noise", "shock", "stress"})
        for b in CALIBRATION:
            for g in GOALS:
                tapes = errors(b, g)
                self.assertEqual(tapes["stress"], [8 * x for x in tapes["noise"]])

    def test_active_speed_uses_all_checkpoints_and_weights_blocks_once(self):
        from uncertainty import time_contrasts

        rows = []
        for b in CALIBRATION:
            data = {
                g: {
                    a: [
                        {"optimal": (float(i < 2) if a == "soft_active" else 0)}
                        for i in range(4)
                    ]
                    for a in ARMS
                }
                for g in GOALS
            }
            rows.append({"block": b, "runs": {"noise": data}})
        effects = time_contrasts(rows)
        self.assertEqual(effects["planned"]["mean"], 0.5)
        self.assertEqual(effects["random"]["paired_deltas"], [0.5] * 24)
