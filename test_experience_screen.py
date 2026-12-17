import unittest
from fractions import Fraction as F
from itertools import product


class ExperienceScreenTests(unittest.TestCase):
    def test_tasks_and_parity_panels(self):
        import experience_screen as s

        for table in s.SOURCE, s.TARGET:
            self.assertEqual(len(set(table)), 5)
            self.assertTrue(all(len(rule) == 8 for rule in table))
            for parity in (0, 1):
                panel = [x for x in product(range(2), repeat=4) if sum(x) % 2 == parity]
                self.assertEqual(
                    [x[:3] for x in panel], list(product(range(2), repeat=3))
                )
        self.assertEqual([r[2] for r in s.SOURCE], [0, 1, 0, 1, 1])
        self.assertEqual([r[3] for r in s.TARGET], [0, 1, 1, 0, 1])

    def test_planner_matches_independent_exhaustive_two_step_search(self):
        import experience_screen as s

        table = ((0, 0, 0), (0, 1, 0), (1, 0, 1))
        rates = (5, 40)

        def payoff(i, j, a, b, deployed):
            total = 0
            for row in table:
                correct = sum(x == y for x, y in zip(row, deployed, strict=True))
                for p in rates:
                    total += (
                        correct
                        * (p if row[i] != a else 100 - p)
                        * (p if row[j] != b else 100 - p)
                    )
            return total

        best = 0
        for i, j, k in product(range(3), repeat=3):
            if i in (j, k):
                continue
            value = sum(
                max(payoff(i, j if a == 0 else k, a, b, r) for r in table)
                for a, b in product(range(2), repeat=2)
            )
            best = max(value, best)
        tree, score = s.optimize(table, rates, 2)
        self.assertEqual(score, F(best, 3 * 3 * 2 * 100**2))
        self.assertEqual(
            score,
            sum(
                s.accuracy(s.distributions(table, tree, p), width=len(table[0]))
                for p in rates
            )
            / 2,
        )
        self.assertRaises(ValueError, s.optimize, table, rates, 4)
        self.assertRaises(ValueError, s.distributions, table, (0, 0, (0, 1, 2)), 5)

    def test_fixed_regime_and_independent_error_draws(self):
        import experience_screen as s

        table = ((0,) * 3, (1,) * 3)
        tree, score = s.optimize(table, (10, 40), 3)
        self.assertEqual(score, F(972 + 648, 2000))
        self.assertEqual(
            s.accuracy(s.distributions(table, tree, 10), width=len(table[0])),
            F(972, 1000),
        )
        self.assertEqual(
            s.accuracy(s.distributions(table, tree, 40), width=len(table[0])),
            F(648, 1000),
        )

    def test_source_methods_share_the_same_law_and_ties_split(self):
        import experience_screen as s

        both = ({8: F(1)}, {4: F(1)})
        self.assertEqual(s.paired_gaps(both, both), {0: F(1)})
        probs = s.selection({1: F(3, 4), -1: F(1, 4)}, (1, 2, 3))
        self.assertEqual(probs, {1: F(3, 4), 2: F(3, 4), 3: F(27, 32)})

    def test_transfer_and_independent_source_null(self):
        import experience_screen as s

        target = ((F(9, 10), F(7, 10)), (F(5, 10), F(7, 10)))
        result = s.transfer(target, (F(1), F(0)))
        self.assertEqual(result["related"], F(8, 10))
        self.assertEqual(result["unrelated"], F(7, 10))
        self.assertEqual(result["reversed"], F(6, 10))
        result = s.transfer(target, (F(1, 3), F(1, 3)))
        self.assertEqual(result["related"], result["unrelated"])

    def test_no_signal_fails_and_all_milestones_are_required(self):
        import experience_screen as s

        result = s.screen((20, 20))
        self.assertFalse(result["passed"])
        self.assertEqual(result["ceiling"], result["blind"])
        for row in result["curve"].values():
            self.assertEqual(row["related"], row["unrelated"])
        self.assertEqual(set(result["curve"]), {1, 2, 4, 8, 16})

    def test_known_label_calibration_and_drift_boundary(self):
        import experience_screen as s

        target = ((F(9, 10), F(7, 10)), (F(5, 10), F(7, 10)))
        self.assertEqual(s.calibration((0, 50), target, 0), F(7, 10))
        self.assertEqual(s.calibration((0, 50), target, 1), F(75, 100))
        self.assertEqual(s.calibration((0, 50), target, 2), F(775, 1000))
        self.assertEqual(s.switch_limit(F(8, 10), F(6, 10), F(7, 10)), F(1, 2))
        self.assertIsNone(s.switch_limit(F(7, 10), F(7, 10), F(7, 10)))

    def test_score_denominator_is_independent_of_predictions(self):
        import experience_screen as s

        self.assertEqual(s.accuracy(({4: F(1)},), width=8), F(1, 2))

    def test_frozen_screen_and_diagnostics_are_separate(self):
        import experience_screen as s

        result = s.study()
        case = result["cases"][0]
        self.assertEqual(case["ceiling"] - case["blind"], F(391, 10000))
        self.assertFalse(result["advance"])
        self.assertTrue(result["null"])
        diag = result["diagnostics"]
        self.assertEqual(diag["calibration"][0], case["blind"])
        self.assertLessEqual(diag["calibration"][48], case["ceiling"])
        self.assertLess(diag["switch_limit_two_points"], diag["switch_break_even"])
