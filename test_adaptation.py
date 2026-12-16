import unittest
from unittest.mock import Mock

from discovery import FIRST, PROBES, WITHIN, held, layout, panel
from inquiry import labels
from adaptation import (
    BLOCKS,
    GOALS,
    demonstration,
    disjoint,
    learn,
    metrics,
    ranks,
    summarize,
)


class AdaptationTest(unittest.TestCase):
    def test_rank_ties_and_disjoint_practice(self):
        self.assertEqual(ranks([9, 2, 2, 11]), [2, 0, 0, 3])
        for block in BLOCKS:
            tasks = demonstration(block)
            self.assertEqual(len(tasks), 2)
            self.assertNotEqual(tasks[0].laws, tasks[1].laws)
            for task in tasks:
                self.assertTrue(disjoint(task.laws))
        self.assertEqual(len({layout(b) for b in BLOCKS}), 24)

    def test_only_feedback_varies(self):
        log = Mock()
        log.ask.return_value = (1, 2, 0, -2)
        rules = learn(log, 24000)
        self.assertEqual(log.ask.call_count, 5)
        self.assertEqual(rules["blind"]["accuracy"], rules["blind"]["elimination"])
        self.assertEqual(len({call.args[1] for call in log.ask.call_args_list}), 1)
        messages = {
            call.args[0].split("/", 1)[1]: call.args[2]
            for call in log.ask.call_args_list
        }
        for goal in GOALS:
            for text in messages.values():
                self.assertNotIn(goal, text.lower())
                self.assertEqual(
                    [s.split(" reward=")[0] for s in text.splitlines()],
                    messages["blind"].splitlines(),
                )
            real, shuffled = (
                [
                    int(s.split(" reward=")[1])
                    for s in messages[f"{arm}/{goal}"].splitlines()[-16:]
                ]
                for arm in ("real", "shuffled")
            )
            self.assertEqual(shuffled, real[1:8] + real[:1] + real[9:] + real[8:9])
            for i, t in enumerate(demonstration(24000)):
                self.assertEqual(
                    real[8 * i : 8 * i + 8],
                    ranks([labels(t.laws, k)[goal] for k in PROBES]),
                )

    def test_counterfactual_scoring_and_gate(self):
        tasks = panel(23976)
        same = metrics(tasks, dict.fromkeys(GOALS, FIRST))
        self.assertEqual(same["both"], 0)
        self.assertEqual(same["changed"], 0)
        self.assertEqual(same["specific_accuracy"], 0)
        oracle = metrics(tasks, dict(accuracy="greedy", elimination="balanced"))
        for key in (
            "optimal_accuracy",
            "optimal_elimination",
            "both",
            "changed",
            "specific_accuracy",
            "specific_elimination",
        ):
            self.assertEqual(oracle[key], 1)
        self.assertGreater(
            metrics(tasks, dict(accuracy=WITHIN, elimination=(0, 0, 1, 1)))["both"], 0
        )
        rows = {
            b: dict(real=oracle, shuffled=same, blind=same, reference=oracle)
            for b in BLOCKS
        }
        self.assertTrue(summarize(rows)["useful"])
        for b in BLOCKS:
            rows[b]["shuffled"] = oracle
        self.assertFalse(summarize(rows)["adapted"])
        self.assertFalse(summarize(rows)["useful"])

    def test_empty_conflict_set_cannot_count_as_success(self):
        task = next(
            held(23976, i) for i in range(16) if not disjoint(held(23976, i).laws)
        )
        with self.assertRaises(ValueError):
            metrics([task], dict.fromkeys(GOALS, FIRST))
