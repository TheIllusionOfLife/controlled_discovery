import unittest
from collections import Counter
from itertools import permutations

from discovery import FIRST, WITHIN, layout
from longitudinal import (
    ARMS,
    BLOCKS,
    course,
    draw,
    select,
    summarize,
    validate_schedule,
)


class LongitudinalTests(unittest.TestCase):
    def test_counterbalanced_orders_and_fresh_repeat(self):
        self.assertEqual(len(BLOCKS), 48)
        self.assertEqual(
            Counter(layout(b) for b in BLOCKS), {p: 2 for p in permutations(range(4))}
        )
        self.assertEqual(
            Counter(tuple(f for f, _ in course(b)[:3]) for b in BLOCKS),
            {p: 8 for p in permutations(range(3))},
        )
        for b in BLOCKS:
            self.assertEqual(course(b)[3:], [(e, 1) for e, s in course(b)[:3]])
            self.assertTrue(all(s == 0 for _, s in course(b)[:3]))
        self.assertEqual(validate_schedule(BLOCKS[:2]), 120)
        with self.assertRaises(ValueError):
            validate_schedule([BLOCKS[0], BLOCKS[0]])

    def test_random_has_no_access_to_task_or_previous_rule(self):
        draws = [draw(b, s) for b in BLOCKS for s in range(1, 6)]
        self.assertEqual(len(draws), 240)
        self.assertEqual(draws[0], draw(BLOCKS[0], 1))
        self.assertTrue(
            all(len(w) == 4 and all(-3 <= x <= 3 for x in w) for w in draws)
        )
        self.assertGreater(len(set(draws)), 150)

    def test_identical_start_and_equal_selection(self):
        b = BLOCKS[0]
        first = select(b, 0, {}, FIRST, FIRST)
        self.assertEqual({first[a]["kept"] for a in ARMS}, {FIRST})
        self.assertEqual({first[a]["proposal"] for a in ARMS}, {FIRST})
        next_step = select(b, 1, first, (1, 1, 1, 1), WITHIN)
        self.assertEqual(next_step["selected"]["kept"], FIRST)
        self.assertEqual(next_step["random"]["proposal"], draw(b, 1))
        self.assertEqual(next_step["revised"]["proposal"], WITHIN)
        for arm in ARMS:
            row = next_step[arm]
            self.assertEqual(
                row["kept"], row["proposal"] if row["after"] > row["before"] else FIRST
            )
        self.assertEqual(len({next_step[a]["before"] for a in ARMS}), 1)

    def test_report_distinguishes_early_gain_from_continued_growth(self):
        rows = []
        for block in BLOCKS:
            for step in range(6):
                row = dict(block=block, step=step)
                for arm in (*ARMS, "fresh", "proposed"):
                    score = 0.76 if step == 0 else 0.80
                    row[arm] = dict(accuracy=score, switch=score, ball=score)
                rows.append(row)
        results = summarize(rows)
        self.assertTrue(results["replicated"])
        self.assertFalse(results["continued"])
        self.assertFalse(results["revision_advantage"])
        self.assertEqual(results["effects"]["late_gain"]["mean"], 0)
        for r in rows:
            if r["step"] == 5:
                r["revised"] = dict(accuracy=0.84, switch=0.84, ball=0.84)
        self.assertTrue(summarize(rows)["continued"])
        self.assertTrue(summarize(rows)["revision_advantage"])
        for damaged in (rows[1:], rows + rows[:1]):
            with self.assertRaises(ValueError):
                summarize(damaged)
