import unittest
from dataclasses import replace
from itertools import combinations

from discovery import cells, measure, panel, reward, PROBES
from procedures import compile_rule
from representation import (
    BLOCKS,
    CALIBRATION,
    encode,
    packet,
    prompt,
    score,
    evaluate,
    collision,
    library,
    fit,
    freeze,
    summarize,
    controls,
)


class RepresentationTests(unittest.TestCase):
    def test_local_data_are_verified_and_sealed(self):
        self.assertFalse(set(BLOCKS) & set(CALIBRATION))
        self.assertEqual(len(BLOCKS), 48)
        for b in BLOCKS[:2]:
            rows = packet(b)
            self.assertEqual(len(rows), 20)
            self.assertEqual(
                set(rows),
                {
                    (*encode(b, x, n), max(x, n - x))
                    for n in range(1, 6)
                    for x in range(n + 1)
                },
            )
            real = prompt(b, "real")
            scrambled = prompt(b, "scrambled")
            self.assertNotEqual(real, scrambled)
            self.assertNotIn("reward=", prompt(b, "blind"))
            self.assertEqual(
                sorted(
                    x.split("reward=")[1] for x in real.splitlines() if "reward=" in x
                ),
                sorted(
                    x.split("reward=")[1]
                    for x in scrambled.splitlines()
                    if "reward=" in x
                ),
            )
            self.assertNotIn("max(x", real)
            self.assertNotIn("target", real)
        self.assertEqual(encode(BLOCKS[0], 2, 5), encode(BLOCKS[1], 2, 5)[::-1])

    def test_recoverable_utility_and_original_decoder(self):
        for b in BLOCKS[:2]:
            expr = fit(packet(b))
            self.assertIn(expr, library())
            rule = compile_rule(expr)
            tasks = panel(b)
            for t in tasks:
                for k in PROBES:
                    self.assertEqual(score(b, t.laws, k, rule), reward(t.laws, k))
            r = evaluate(b, expr, tasks, collision(b))
            self.assertTrue(r["exact"])
            self.assertTrue(r["separates"])
            self.assertEqual(
                r["accuracy"], sum(measure(t, "greedy") for t in tasks) / 16
            )
            self.assertEqual(
                r,
                evaluate(b, expr, [replace(t, answer=0) for t in tasks], collision(b)),
            )

    def test_same_old_features_different_rewards(self):
        b = BLOCKS[0]
        laws, i, j = collision(b)
        self.assertEqual(cells(laws, i), cells(laws, j))
        self.assertNotEqual(reward(laws, i), reward(laws, j))
        self.assertIn((i, j), combinations(PROBES, 2))
        self.assertEqual(len(set(laws)), 8)
        r = evaluate(b, "x+y", panel(b), collision(b))
        self.assertFalse(r["separates"])
        self.assertEqual(
            r["accuracy"], sum(measure(t, (0, 0, 0, 0)) for t in panel(b)) / 16
        )

    def test_preserve_failures_and_no_retry(self):
        class Invalid:
            calls = 0

            def ask(self, key, seed, message, *, note):
                self.calls += 1
                return "x.__class__"

        b = BLOCKS[0]
        log = Invalid()
        proposals = freeze(log, b)
        self.assertEqual(log.calls, 3)
        bad = evaluate(b, proposals["real"], panel(b), collision(b))
        self.assertFalse(bad["valid"])
        self.assertEqual(
            bad["accuracy"], evaluate(b, "0", panel(b), collision(b))["accuracy"]
        )
        with self.assertRaises(ValueError):
            summarize([])

    def test_symbolic_fit_has_matched_controls(self):
        b = CALIBRATION[0]
        methods = controls(b)
        self.assertEqual(methods["partial"], fit(packet(b)[:3]))
        self.assertEqual(methods["rotated"], fit(packet(b, True)))
        self.assertNotEqual(methods["rotated"], methods["symbolic"])
