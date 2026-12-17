import unittest
from collections import Counter
from unittest.mock import Mock, patch

from counterexamples import (
    ARMS,
    BLOCKS,
    allocate,
    learn,
    pick,
    pool,
    study,
    summarize,
    update_prompt,
)
from discovery import FIRST, WITHIN, canonical, choose, layout, PROBES, reward
from growth import curriculum
from series26 import STUDIES


class CounterexampleTests(unittest.TestCase):
    def test_balanced_and_registered(self):
        self.assertIs(STUDIES["counterexamples"], study)
        self.assertEqual(len(BLOCKS), 48)
        self.assertEqual(set(Counter(map(layout, BLOCKS)).values()), {2})
        self.assertEqual(set(Counter(map(curriculum, BLOCKS)).values()), {8})
        menus = pool(24048)
        self.assertEqual(len({tuple(sorted(m.laws)) for m in menus}), 24)
        self.assertEqual(
            Counter(m.family for m in menus),
            {"threshold": 8, "interval": 8, "circuit": 8},
        )

    def test_verified_disagreement_and_fallback(self):
        self.assertEqual(pick([8, 2, 5], [8, 7, 8], [8, 8, 9]), (1, "win"))
        self.assertEqual(pick([8, 2, 5], [8, 2, 5], [8, 3, 9]), (1, "fallback"))
        self.assertEqual(pick([8, 2, 5], None, [8, 3, 9]), (2, "maximum"))
        self.assertEqual(pick([8, 2, 5], [8, 1, 5], [8, 2, 5]), (0, "unavailable"))
        self.assertEqual(pick([2, 5], [4, 7], [4, 7]), (0, "win"))

    def test_swapping_preserves_evidence_and_hidden_weights(self):
        b = 24048
        menus = pool(b)
        initial = [FIRST, tuple(WITHIN[i] for i in layout(b))]
        assigned = allocate(b, menus, initial, initial[1], initial)
        for i in range(2):
            self.assertEqual(assigned[i]["replay"], assigned[1 - i]["targeted"])
            self.assertEqual(assigned[i]["private"][1], "fallback")
            for arm in ARMS:
                if arm == "replay":
                    continue
                m = menus[assigned[i][arm][0]]
                k = choose(m.laws, PROBES, canonical(b, initial[i]))
                self.assertLess(
                    reward(m.laws, k), max(reward(m.laws, j) for j in PROBES)
                )
        msg = update_prompt(b, menus[0], FIRST)
        self.assertEqual(msg.count("reward="), 8)
        self.assertIn(str(list(FIRST)), msg)
        for word in ("targeted", "private", "peer", "replay", "maximum"):
            self.assertNotIn(word, msg.lower())

    def test_common_seed_cache_budget_and_private_context(self):
        log = Mock()
        log.ask.return_value = FIRST
        trial = learn(log, 24048)
        calls = [c.args for c in log.ask.call_args_list]
        self.assertEqual(len(calls), len({(seed, prompt) for _, seed, prompt in calls}))
        self.assertEqual(
            len({seed for key, seed, msg in calls if "/update/" in key}), 2
        )
        self.assertEqual(
            len({seed for key, seed, msg in calls if "/review/" in key}), 1
        )
        self.assertEqual(sum("Earlier retained" in msg for _, _, msg in calls), 1)
        self.assertEqual(len(trial), 2)
        for row in trial:
            self.assertEqual(set(row["arms"]), set(ARMS))
            self.assertEqual(
                row["arms"]["targeted"]["request"], row["arms"]["replay"]["request"]
            )

    def test_gate_averages_within_block_and_requires_both_controls(self):
        def record(x):
            return dict(
                accuracy=x,
                switch=x,
                ball=x,
                changed_from_initial=0,
                changed_from_targeted=0,
            )

        scores = {
            b: [
                {
                    a: record(0.80 if a == "targeted" else 0.77)
                    for a in (*ARMS, "initial")
                }
                for _ in range(2)
            ]
            for b in BLOCKS
        }
        out = summarize(scores)
        self.assertTrue(out["passed"])
        self.assertEqual(len(out["effects"]["replay"]["paired_deltas"]), 48)
        for b in BLOCKS:
            scores[b][0]["replay"] = record(0.83)
        self.assertFalse(summarize(scores)["passed"])
        scores[BLOCKS[0]].pop()
        with self.assertRaises(ValueError):
            summarize(scores)

    @patch("counterexamples.panel", side_effect=AssertionError("early test access"))
    def test_no_test_access_during_learning(self, panel):
        log = Mock()
        log.ask.return_value = FIRST
        learn(log, 24048)
        panel.assert_not_called()
