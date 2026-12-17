import unittest
from collections import Counter
from dataclasses import replace
from itertools import permutations
from statistics import mean
from unittest.mock import patch

from benchmark import play
from discovery import PROBES, layout, practice, reward, cells
from aggregate import (
    BLOCKS,
    CALIBRATION,
    Program,
    table,
    partition,
    predict,
    space,
    target_structure,
    training,
    search,
    trial,
    unseen,
    pair_for,
    measure,
    select,
    study,
    summarize,
)


class AggregateTests(unittest.TestCase):
    def test_anonymous_observations_and_whole_rewards(self):
        b = CALIBRATION[0]
        self.assertFalse(set(CALIBRATION) & set(BLOCKS))
        self.assertEqual(
            Counter(map(layout, BLOCKS)), {p: 2 for p in permutations(range(4))}
        )
        real, sham = training(b)
        self.assertEqual(len(real), 32)
        self.assertEqual([x for x, _ in real], [x for x, _ in sham])
        self.assertNotEqual(real, sham)
        for i in range(0, 32, 8):
            ys = [y for _, y in real[i : i + 8]]
            self.assertEqual([y for _, y in sham[i : i + 8]], ys[1:] + ys[:1])
        for rows, y in real:
            self.assertEqual(len(rows), 64)
            self.assertTrue(all(len(row) == 4 for row in rows))
            self.assertIsInstance(y, int)
            self.assertEqual(
                predict(rows, Program(*target_structure(b), "max(x,(y-x))")), y
            )

    def test_partition_and_whole_utility(self):
        data = ((1, 0, 1, 0), (0, 1, 0, 1), (0, 1, 0, 0))
        counts = partition(data, 3, (0, 1))
        self.assertEqual(sorted(counts), [(1, 1), (1, 2)])
        self.assertEqual(partition(data, 3, ()), ((2, 3),))
        self.assertEqual(predict(data, Program(3, (0, 1), "sum", "x")), 2)
        for b in CALIBRATION:
            laws = practice(b, 0, 0).laws
            p = Program(*target_structure(b), "max((y-x),x)")
            for k in PROBES:
                records = table(b, laws, k)
                self.assertEqual(predict(records, p), reward(laws, k))
                self.assertEqual(
                    predict(tuple(reversed(records)), p), predict(records, p)
                )

    def test_programs_and_exact_budget(self):
        pool = space()
        self.assertEqual(len(pool), len(set(pool)))
        self.assertEqual(len(set(p[:3] for p in pool)), 96)
        self.assertTrue(all(p.field not in p.keys for p in pool))
        b = CALIBRATION[0]
        data, _ = training(b)
        with self.assertRaises(ValueError):
            search(b, data[:-1])
        r = search(b, data)
        self.assertEqual(r["cost"], len(pool) * 6)
        self.assertEqual(r["random_cost"], r["cost"])
        self.assertEqual(r["survivors"], [len(pool) // n for n in (1, 2, 4, 8, 16)])
        self.assertEqual(r["fixed"][:3], target_structure(b))
        self.assertLessEqual(len(r["restricted"].keys), 1)
        self.assertEqual(
            r["loss"], sum(abs(predict(rows, r["learned"]) - y) for rows, y in data)
        )
        self.assertEqual(r, search(b, data))

    def test_transfer_and_diagnostic_never_receive_the_answer(self):
        b = CALIBRATION[0]
        p = Program(*target_structure(b), "max((y-x),x)")
        for i in range(2):
            t = unseen(b, i)
            self.assertNotIn(
                t.family, ("threshold", "interval", "circuit", "switch", "ball")
            )
            self.assertEqual(len({r[:8] for r in t.laws}), 8)
            self.assertEqual(len({r[8:] for r in t.laws}), 8)

            def simulate(h):
                laws = list(t.laws)

                def observe(e):
                    if e["event"] == "observe":
                        k = ord(e["probe"]) - 65
                        laws[:] = [r for r in laws if r[k] == e["outcome"]]

                return play(
                    replace(t, answer=h),
                    lambda menu: chr(
                        65 + select(b, tuple(laws), tuple(ord(k) - 65 for k in menu), p)
                    ),
                    observe,
                )["score"]

            self.assertEqual(measure(b, t.laws, p), mean(map(simulate, range(8))))
        laws, i, j = pair_for(b, unseen)
        self.assertEqual(cells(laws, i), cells(laws, j))
        self.assertNotEqual(reward(laws, i), reward(laws, j))

    def test_freeze_before_test_and_require_complete_blocks(self):
        with patch("aggregate.unseen", side_effect=AssertionError):
            t = trial(CALIBRATION[0])
        self.assertEqual(t["cost"], t["random_cost"])
        events = []

        def freeze(b):
            events.append("fit")
            return b

        def test(b, generator):
            events.append("test")
            return b

        with (
            patch("aggregate.trial", side_effect=freeze),
            patch("aggregate.assess", side_effect=test),
            patch("aggregate.summarize", return_value={}),
        ):
            study(False)
        self.assertEqual(events, ["fit"] * 48 + ["test"] * 48)
        with self.assertRaises(ValueError):
            summarize([], BLOCKS)

    def test_same_breadth_fixed_budget_and_checkpoint_replay(self):
        b = CALIBRATION[1]
        data, _ = training(b)
        r = search(b, data)
        self.assertEqual(r["broad_cost"], r["cost"])
        self.assertEqual(r["broad_cost"], 6 * len(space()))
        self.assertLessEqual(
            sum(abs(predict(rows, r["broad"]) - y) for rows, y in data[:6]),
            sum(abs(predict(rows, r["early"]) - y) for rows, y in data[:6]),
        )
        for step in r["trajectory"]:
            self.assertEqual(
                step["error"],
                sum(
                    abs(predict(rows, step["program"]) - y)
                    for rows, y in data[: step["rows"]]
                ),
            )

    def test_unseen_families_exclude_threshold_and_interval_variants(self):
        # An exact-one relation and a signed inner product are both nonlinear.
        for i, family in enumerate(("one_of_three", "inner_product")):
            t = unseen(CALIBRATION[0], i)
            self.assertEqual(t.family, family)
            self.assertTrue(all(row.count("1") in (6, 10) for row in t.laws))
