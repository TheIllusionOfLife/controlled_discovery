import unittest
from collections import Counter
from unittest.mock import Mock, patch

from specialties import FIELDS, FRESH, oracle


class CompositionTests(unittest.TestCase):
    def test_language_and_truth(self):
        import composition as c

        self.assertEqual(len(c.PROGRAMS), 152)
        self.assertEqual(len(set(c.PROGRAMS)), 152)
        for b in FRESH:
            demos = c.demos(b)
            tasks = c.test_labs(b)
            self.assertEqual(len({m.readings for m in demos + tasks}), 26)
            self.assertEqual(len(set(m.answer for m in demos)), 2)
            self.assertEqual(
                Counter(t.answer for t in tasks), dict.fromkeys(range(4), 6)
            )
            left, right = oracle(b)
            self.assertEqual(c.accuracy(tasks, left + "&" + right), 1)
            self.assertEqual(c.accuracy(tasks, right + "&" + left), 1)
            self.assertEqual(max(c.accuracy(tasks, w) for w in (left, right)), 0.5)
            self.assertEqual(c.accuracy(tasks, left + "^" + right), 0)
        with self.assertRaises(ValueError):
            c.select(tasks[0], "X+")

    def test_source_and_ordered_private_practice(self):
        import composition as c

        history = c.source()
        b = FRESH[0]
        log = Mock()
        log.ask.return_value = "D-"
        row = c.train(log, b, FIELDS[0], history[str(b)])
        calls = [call for call in log.ask.call_args_list if "/private/" in call.args[0]]
        self.assertEqual(len(calls), 2)
        self.assertIn("Previous rule " + row["first"], calls[0].args[2])
        self.assertIn("Previous rule D-", calls[1].args[2])
        self.assertEqual(row["private_second"], "D-")
        self.assertEqual(row["peer"], history[str(b)][FIELDS[1]]["trained"]["second"])
        self.assertEqual(set(row["arms"]), set(c.ARMS))
        prompts = [call for call in log.ask.call_args_list if "/merge/" in call.args[0]]
        self.assertEqual(len({call.args[1] for call in prompts}), 1)
        self.assertEqual(len({tuple(call.kwargs["programs"]) for call in prompts}), 1)
        for call in prompts:
            self.assertNotRegex(
                call.args[2].lower(),
                "peer|solo|exchange|private|shuffled|recurrence|intervention",
            )
            self.assertEqual(call.args[2].count("answer="), 2)
        with patch("composition.ROOT") as root:
            root.__truediv__.return_value.read_text.return_value = "{}"
            with self.assertRaisesRegex(ValueError, "source"):
                c.source()

    def test_blind_to_provenance_and_cache(self):
        import composition as c

        row = {
            f: dict(trained=dict(second="B+"), shuffled=dict(second="B+"))
            for f in FIELDS
        }
        log = Mock()
        log.ask.return_value = "B+"
        d = c.train(log, FRESH[0], FIELDS[0], row)
        self.assertEqual(d["arms"]["exchange"], d["arms"]["private"])
        self.assertEqual(d["arms"]["exchange"], d["arms"]["shuffled"])
        self.assertEqual(log.ask.call_count, 4)

    def test_paired_decisions_are_separate(self):
        import composition as c

        def score(x):
            return dict(
                exchange=0.94,
                private=x,
                shuffled=0.60,
                own=0.49,
                best=0.5,
                intersection=1,
            )

        data = {b: [score(0.94), score(0.94)] for b in FRESH}
        result = c.summarize(data)
        self.assertTrue(result["combined"])
        self.assertFalse(result["social"])
        self.assertFalse(result["beyond_intersection"])
        self.assertEqual(len(result["effects"]["private"]["paired_deltas"]), 24)
        for rows in data.values():
            rows[0]["private"] = 0.5
        self.assertTrue(c.summarize(data)["social"])
        data[FRESH[0]].pop()
        with self.assertRaises(ValueError):
            c.summarize(data)
