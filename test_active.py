import unittest
from collections import Counter
from itertools import product
from unittest.mock import Mock, patch


class ActiveTests(unittest.TestCase):
    def test_split_has_no_repeated_reading_and_balances_both_causes(self):
        import active as a
        from specialties import oracle, order

        self.assertEqual(len({order(b) for b in a.BLOCKS}), 24)
        for b in a.BLOCKS:
            x, y = oracle(b)
            panels = [a.panel(b, test) for test in (False, True)]
            self.assertEqual(set(panels[0] + panels[1]), set(product((0, 1), repeat=4)))
            for rows in panels:
                self.assertEqual(len(rows), 8)
                self.assertEqual(
                    set(
                        Counter(
                            (a.predict(x, r), a.predict(y, r)) for r in rows
                        ).values()
                    ),
                    {2},
                )
                for op in a.OPS:
                    truth = a.outcomes(b, rows, op)
                    self.assertEqual(truth, [a.predict(x + op + y, r) for r in rows])
                    self.assertEqual(sum(truth), {"&": 2, "|": 6, "^": 4}[op])
        with self.assertRaises(ValueError):
            a.predict("A+?B-", panels[0][0])

    def test_update_and_empty_version_space(self):
        import active as a

        grid = [[0, 1, 1], [1, 0, 0], [1, 0, 1]]
        self.assertEqual(a.best(grid, {}), ([0, 1, 2], 0))
        self.assertEqual(a.best(grid, {0: 1}), ([1, 2], 0))
        self.assertEqual(a.best(grid, {0: 1, 2: 1}), ([2], 0))
        self.assertEqual(a.best(grid, {0: 0, 1: 0}), ([0, 1, 2], 1))
        self.assertEqual(a.best(grid, {1: 1, 0: 1}), a.best(grid, {0: 1, 1: 1}))

    def test_unobserved_outcomes_cannot_affect_questions(self):
        import active as a

        grid = [[0, 1, 1], [1, 0, 0], [1, 0, 1]]
        calls = []

        def ask(step, question, options):
            calls.append((step, question, options))
            return options[0]

        left = a.inquire(grid, [1, 0, 0], ask)
        right = a.inquire(grid, [1, 0, 1], ask)
        self.assertEqual(calls[:2], calls[2:])
        self.assertEqual(left, right)
        self.assertEqual(len(set(left["queries"])), 2)
        self.assertEqual(left["winner"], 1)
        self.assertEqual(len(calls[0][2]), 3)
        self.assertEqual(len(calls[1][2]), 2)

    def test_exact_random_and_greedy_baselines(self):
        import active as a

        rows = [[0, 0, 0], [1, 0, 0]]
        self.assertAlmostEqual(a.random_score(rows, [1, 0, 0], [0, 1]), 2 / 3)
        self.assertEqual(a.greedy_score(rows, [1, 0, 0], [0, 1]), 1)
        self.assertEqual(len(a.FULL), 80)
        for b in a.BLOCKS:
            from specialties import oracle

            x, y = oracle(b)
            readings = a.panel(b, False)
            grid = a.matrix([x + op + y for op in a.OPS], readings)
            for i in range(3):
                self.assertEqual(
                    a.greedy_score(grid, grid[i], [int(j == i) for j in range(3)]), 1
                )

    def test_yoked_prompts_and_cache(self):
        import active as a

        log = Mock()
        log.ask.side_effect = lambda key, seed, prompt, programs: programs[0]
        b = a.BLOCKS[0]
        with patch(
            "active.panel",
            side_effect=lambda block, test: self.fail("early test use")
            if test
            else list(product((0, 1), repeat=4))[:8],
        ):
            row = a.learn(log, b)
        original, private = row["arms"]["exchange"], row["arms"]["private"]
        self.assertNotEqual(original["second"][0], private["second"][0])
        self.assertEqual(original["second"][1], private["second"][1])
        for field in ("proposal", "shortlist", "laws"):
            self.assertEqual(original[field], private[field])
        self.assertEqual(len(row["arms"]["exchange"]["laws"]), 3)
        seen = set()
        for call in log.ask.call_args_list:
            key, seed, prompt = call.args
            self.assertNotRegex(prompt.lower(), "exchange|private|shuffled")
            signature = seed, prompt, tuple(call.kwargs["programs"])
            self.assertNotIn(signature, seen)
            seen.add(signature)

    def test_contrasts_require_complete_blocks_and_separate_claims(self):
        import active as a

        scores = {
            b: dict(
                exchange=0.92,
                private=0.92,
                shuffled=0.61,
                initial=0.6,
                random=0.9,
                restricted=0.98,
                full=0.8,
                ideal=1,
            )
            for b in a.BLOCKS
        }
        r = a.summarize(scores)
        self.assertTrue(r["transfer"])
        self.assertFalse(r["active_gain"])
        self.assertFalse(r["social"])
        scores.pop(a.BLOCKS[0])
        with self.assertRaises(ValueError):
            a.summarize(scores)
