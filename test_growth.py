import unittest
from collections import Counter
from itertools import permutations

from discovery import FIRST, WITHIN, accuracy, canonical, layout, practice
from growth import curriculum, development, promote, revise, summarize, assess, BLOCKS


class GrowthTests(unittest.TestCase):
    def test_counterbalanced_curriculum_and_disjoint_validation(self):
        self.assertEqual(
            Counter(curriculum(b) for b in BLOCKS),
            {p: 4 for p in permutations(range(3))},
        )
        for episode in range(3):
            panel = development(1300, episode)
            self.assertEqual(len(panel), 8)
            self.assertFalse(
                set(panel) & {practice(1300, episode, i) for i in range(4)}
            )
            self.assertEqual(
                {t.family for t in panel}, {practice(1300, episode, 0).family}
            )

    def test_promotion_respects_feature_permutation_and_ties(self):
        block = 1301
        good = tuple(WITHIN[i] for i in layout(block))
        self.assertEqual(canonical(block, good), WITHIN)
        tasks = development(block, 0)
        better = accuracy(tasks, WITHIN) > accuracy(tasks, FIRST)
        trial = promote(block, tasks, FIRST, good)
        self.assertEqual(trial["kept"], good if better else FIRST)
        self.assertEqual(trial["before"], accuracy(tasks, FIRST))
        self.assertEqual(trial["after"], accuracy(tasks, WITHIN))
        self.assertEqual(promote(block, tasks, FIRST, (2, 2, 2, 2))["kept"], FIRST)
        self.assertEqual(promote(block, tasks, None, good)["kept"], good)

    def test_reset_has_no_history_and_revision_uses_only_current_packet_and_weights(
        self,
    ):
        fresh = revise(1300, 0, None)
        update = revise(1300, 0, (-1, 2, -3, 0))
        self.assertIn("[-1, 2, -3, 0]", update)
        self.assertNotIn("Earlier", fresh)
        self.assertEqual(fresh.count("reward="), 16)
        self.assertEqual(update.count("reward="), 16)
        self.assertNotIn("switch", update)

    def test_three_checkpoints_and_summary(self):
        rows = []
        for block in BLOCKS:
            for arm in ("reset", "selected", "revised"):
                for ep in range(3):
                    rows.append(
                        dict(
                            block=block,
                            arm=arm,
                            step=ep,
                            accuracy=0.5 + (0.02 * ep if arm == "revised" else 0),
                            switch=0.5,
                            ball=0.5,
                        )
                    )
        report = summarize(rows)
        self.assertAlmostEqual(report["final_minus_initial"]["mean"], 0.04)
        self.assertAlmostEqual(report["final_minus_selected"]["mean"], 0.04)
        for incomplete in [rows[1:], rows + rows[:1]]:
            with self.assertRaises(ValueError):
                summarize(incomplete)
        summary = assess(1301, 0, "reset", FIRST)
        self.assertEqual(summary["step"], 0)
        self.assertAlmostEqual(
            summary["accuracy"], (summary["switch"] + summary["ball"]) / 2
        )
