import unittest
from itertools import product
from unittest.mock import Mock, patch


class DelayedTests(unittest.TestCase):
    def test_threshold_and_recovery(self):
        import delayed as d

        grid = [[0] * 3, [1] * 3]
        self.assertEqual(d.weights(grid, [(0, 1)]), [1, 9])
        self.assertEqual(d.weights(grid, [(0, 1), (1, 0)]), [1, 1])
        self.assertEqual(d.weights(grid, [(0, 1), (1, 0), (2, 0)]), [9, 1])
        self.assertEqual(d.weights(grid, [(0, 1), (1, 1)]), [0, 81])
        self.assertEqual(d.weights(grid, [(0, 1), (1, 1), (2, 0)]), [0, 81])
        self.assertEqual(d.weights(grid, [(0, 1), (1, 0)], hard=True), [0, 1])
        with self.assertRaises(ValueError):
            d.weights(grid, [(0, 1), (0, 0)])

    def test_tree_and_noise_are_exact(self):
        import delayed as d

        grid = [[0] * 4, [1] * 4]
        spy = Mock(side_effect=lambda grid, obs, mass: len(obs))
        tree = d.build(grid, spy)
        self.assertEqual(spy.call_count, 7)
        self.assertEqual(
            set(tree), {"".join(s) for n in range(3) for s in product("01", repeat=n)}
        )
        self.assertAlmostEqual(d.expect(tree, grid, [0] * 4, [1, 0]), 0.972)
        self.assertAlmostEqual(d.expect(tree, grid, [0] * 4, [1, 0], hard=True), 0.9)
        self.assertAlmostEqual(d.expect(tree, grid, [0] * 4, [1, 0], clean=True), 1)
        self.assertAlmostEqual(d.random_score(grid, [0] * 4, [1, 0]), 0.972)
        self.assertEqual(tree["1"]["mass"], [1, 9])
        self.assertEqual(tree["11"]["mass"], [0, 81])
        with self.assertRaises(ValueError):
            d.build(grid, lambda g, o, m: 0)

    def test_pairing_and_no_leakage(self):
        import delayed as d
        from specialties import order

        self.assertEqual(len(d.PAIRS), 24)
        self.assertEqual(len(set(d.PAIRS.values())), 24)
        self.assertFalse(set(d.PAIRS) & set(d.PAIRS.values()))
        for target, source in d.PAIRS.items():
            self.assertTrue(all(a != b for a, b in zip(order(source), order(target))))
        log = Mock()
        log.ask.side_effect = lambda key, seed, prompt, programs: programs[0]
        b = next(iter(d.PAIRS))
        with patch(
            "delayed.panel",
            side_effect=lambda b, test: self.fail("early test access")
            if test
            else list(product((0, 1), repeat=4))[:8],
        ):
            t = d.train(log, b)
        self.assertEqual(len(t["forms"]), 5)
        self.assertEqual(len(t["trees"]["five"]), 7)
        self.assertEqual(len(t["trees"]["three"]), 7)
        self.assertEqual(len(t["trees"]["hard"]), 7)
        self.assertEqual(len(t["trees"]["previous"]), 3)
        for key, node in t["trees"]["five"].items():
            self.assertEqual(len(node["observed"]), len(key))
        self.assertEqual(
            len({c.args[0] for c in log.ask.call_args_list}), log.ask.call_count
        )

    def test_method_transfer_hides_sensor_names_and_responses(self):
        import delayed as d

        log = Mock()
        log.ask.side_effect = lambda key, seed, prompt, programs: programs[0]
        scores = dict(zip(d.METHODS, (0.6, 0.7, 0.8, 0.9)))
        choices = d.transfer(log, 26159, scores)
        self.assertEqual(set(choices), {"memory", "rotated", "blind"})
        self.assertEqual(log.ask.call_count, 3)
        self.assertEqual(
            len(
                {
                    (c.args[1], tuple(c.kwargs["programs"]))
                    for c in log.ask.call_args_list
                }
            ),
            1,
        )
        for call in log.ask.call_args_list:
            self.assertNotRegex(call.args[2], r"[ABCD][+-]|[&^|]|26159")
        self.assertEqual(len({c.args[2] for c in log.ask.call_args_list}), 3)

    def test_separate_gates(self):
        import delayed as d

        data = {
            b: dict(
                five=0.8,
                three=0.73,
                hard=0.8,
                random=0.8,
                memory=0.82,
                blind=0.78,
                rotated=0.75,
                uniform=0.75,
            )
            for b in d.PAIRS
        }
        result = d.summarize(data)
        self.assertTrue(result["retention"])
        self.assertFalse(result["delay"])
        self.assertFalse(result["active"])
        self.assertTrue(result["carry"])
        data.pop(next(iter(data)))
        with self.assertRaises(ValueError):
            d.summarize(data)

    def test_equal_law_totals_are_tied_in_block_26155(self):
        from statistics import mean

        import delayed as d

        five = mean([0.7, 0.75, 0.95])
        three = mean([0.655, 0.75, 0.995])
        data = {
            b: dict.fromkeys(
                (
                    "five",
                    "three",
                    "hard",
                    "random",
                    "memory",
                    "blind",
                    "rotated",
                    "uniform",
                ),
                three,
            )
            for b in d.PAIRS
        }
        data[26155]["five"] = five
        contrasts = d.summarize(data)["contrasts"]
        self.assertEqual(contrasts["five-three"]["paired_deltas"], [0.0] * 24)
