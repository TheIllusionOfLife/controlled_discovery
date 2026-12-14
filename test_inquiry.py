import unittest
from collections import Counter
from itertools import permutations
from unittest.mock import patch

from aggregate import layout, space, table, predict
from discovery import practice, reward
from inquiry import (
    ARMS,
    BLOCKS,
    CALIBRATION,
    GOALS,
    BUDGET,
    labels,
    menu,
    predictions,
    choose,
    plan,
    investigate,
    transfer,
    study,
    summarize,
)


class InquiryTests(unittest.TestCase):
    def test_balance_and_hidden_rewards(self):
        self.assertFalse(set(BLOCKS) & set(CALIBRATION))
        self.assertGreater(min(CALIBRATION), 1871)
        self.assertEqual(
            Counter(map(layout, BLOCKS)), {p: 2 for p in permutations(range(4))}
        )
        self.assertEqual(set(GOALS), {"accuracy", "conflict", "elimination"})
        laws = ("0" * 16, "0" * 8 + "1" * 8, "1" * 16)
        self.assertEqual(
            labels(laws, 0), {"accuracy": 16, "conflict": -8, "elimination": 16}
        )
        for k in range(8):
            rows = practice(CALIBRATION[0], 1, 0).laws
            self.assertEqual(labels(rows, k)["accuracy"], reward(rows, k))

    def test_prediction_matrix_does_not_observe_labels(self):
        b = CALIBRATION[0]
        with patch("inquiry.labels", side_effect=AssertionError):
            pool = menu(b)
            self.assertEqual(len(pool), 32)
            rows = table(b, *pool[0])
            values = predictions(rows)
        self.assertEqual(len(values), len(space()))
        for i in range(0, len(values), 313):
            self.assertEqual(values[i], predict(rows, space()[i]))
        for goal in GOALS:
            self.assertIn(labels(*pool[0])[goal], values)

    def test_adaptive_choice_and_no_query_leakage(self):
        # A separates the population in half. B is useful only on the left,
        # C only on the right. A plan fixed in advance must pick one.
        matrix = [(0, 0, 1, 1), (0, 1, 1, 1), (0, 0, 0, 1), (0, 0, 0, 0)]
        self.assertEqual(choose(matrix, range(4), [0, 1, 2, 3]), 0)
        self.assertEqual(choose(matrix, range(2), [1, 2, 3]), 1)
        self.assertEqual(choose(matrix, [2, 3], [1, 2, 3]), 2)
        self.assertEqual(plan(matrix, [0, 1, 2, 3], 2), [0, 1])
        for truth, second in ((0, 1), (3, 2)):
            calls = []

            def reveal(k):
                calls.append(k)
                return matrix[k][truth]

            trace = investigate(matrix, range(4), [0, 1, 2, 3], reveal, 2)
            self.assertEqual(calls, [0, second])
            self.assertEqual([s["remaining"] for s in trace], [2, 1])
            self.assertEqual(trace[-1]["winner"], truth)
        with self.assertRaises(ValueError):
            investigate(matrix, range(4), [0, 1, 2, 3], lambda _: 99, 2)
        with self.assertRaises(ValueError):
            investigate(matrix, range(4), [0, 1, 2, 3], lambda _: 0, 2, order=[0, 0])

    def test_identical_evidence_gives_identical_winners(self):
        matrix = [(0, 0, 0), (1, 1, 0), (0, 0, 1), (1, 1, 0)]
        trace = investigate(
            matrix,
            [1, 2, 0],
            list(range(4)),
            lambda k: matrix[k][1],
            4,
            order=[1, 0, 3, 2],
        )
        self.assertEqual([s["remaining"] for s in trace], [2] * 4)
        self.assertEqual([s["winner"] for s in trace], [1] * 4)
        self.assertEqual(len({s["query"] for s in trace}), 4)

    def test_transfer_penalizes_bad_choices_and_handles_ties(self):
        # Each record contains the realized utility vector and predicted vectors.
        scored = transfer([([1, 4, 4], [4, 4, 1]), ([2, 2], [0, 0])])
        self.assertEqual(scored["optimal"], 0.5)
        self.assertEqual(scored["regret"], 0.5)
        self.assertEqual(scored["exact"], 0.0)
        self.assertEqual(transfer([([1, 4, 4], [1, 4, 4])])["exact"], 1.0)

    def test_all_arms_frozen_before_assessment_and_complete(self):
        self.assertEqual(set(ARMS), {"active", "random", "fixed", "planned"})
        self.assertEqual(BUDGET, 4)
        events = []
        with (
            patch("inquiry.freeze", side_effect=lambda b: events.append("fit")),
            patch("inquiry.assess", side_effect=lambda row, g: events.append("test")),
            patch("inquiry.summarize", return_value={}),
        ):
            study(False)
        self.assertEqual(events, ["fit"] * 48 + ["test"] * 48)
        with self.assertRaises(ValueError):
            summarize([], BLOCKS)

    def test_identification_time_is_censored_before_averaging(self):
        from inquiry import identification_time

        def trace(counts):
            return [{"remaining": n, "winner": 0} for n in counts]

        self.assertEqual(identification_time(trace([10, 3, 1, 1])), 3)
        self.assertEqual(identification_time(trace([20, 5, 2, 2])), 5)
        self.assertEqual(identification_time(trace([1, 1, 1, 1])), 1)

    def test_matched_four_query_traces_and_response_consistency(self):
        from inquiry import freeze, DRAWS

        b = CALIBRATION[0]
        pool = menu(b)
        all_traces = freeze(b)["traces"]
        for goal, arms in all_traces.items():
            self.assertEqual(arms["active"][0][0], arms["planned"][0][0])
            for arm, runs in arms.items():
                self.assertEqual(len(runs), DRAWS if arm == "random" else 1)
                for trace in runs:
                    self.assertEqual(len(trace), 4)
                    self.assertEqual(len({s["query"] for s in trace}), 4)
                    for step, s in enumerate(trace):
                        self.assertEqual(s["observed"], labels(*pool[s["query"]])[goal])
                        for past in trace[: step + 1]:
                            self.assertEqual(
                                predict(
                                    table(b, *pool[past["query"]]), space()[s["winner"]]
                                ),
                                past["observed"],
                            )
        for arm in ("planned", "fixed", "random"):
            self.assertEqual(
                len(
                    {
                        tuple(s["query"] for t in arms[arm] for s in t)
                        for arms in all_traces.values()
                    }
                ),
                1,
            )

    def test_evidence_round_trips_one_block_per_line(self):
        import json
        from inquiry import render_report

        for rows in ([], [{"block": 1, "nested": [1, 2]}, {"block": 2}]):
            data = {"summary": {"supported": False}, "rows": rows}
            result = render_report(data)
            self.assertEqual(json.loads(result), data)
            self.assertEqual(
                sum('"block":' in line for line in result.splitlines()), len(rows)
            )
