import unittest
from unittest.mock import Mock, patch


class CoachingTests(unittest.TestCase):
    def test_compact_method_excludes_examples_without_silent_editing(self):
        import coaching as c

        self.assertTrue(c.valid("候補を二群に分け、各群の多数派を数える。"))
        for bad in (
            "",
            "検査Aを選ぶ",
            "手順\n例題",
            "例えば３件",
            "x" * 81,
            "例えば一件",
        ):
            self.assertFalse(c.valid(bad))

    def test_counting_and_first_maximum(self):
        import coaching as c

        menu = (["1100", "1010", "1000", "0111"], ["1100", "1010"])
        self.assertEqual(c.counts(menu), [6, 6, 6, 6])
        result = c.grade(menu, "B", [5, 6, 6, 8])
        self.assertEqual(result["exact"], 2)
        self.assertEqual(result["derived"], "D")
        self.assertEqual(result["direct"], 0.75)
        self.assertEqual(c.grade(menu, "A", [7, 7, 5, 4])["derived"], "A")

    def test_sealed_three_rounds_equal_feedback_and_reset(self):
        import coaching as c

        log = Mock()

        def ask(key, seed, msg, **kwargs):
            if "programs" in kwargs:
                return kwargs["programs"][0]
            return "新しい手順" if "提示情報" in msg else "元の手順"

        log.ask.side_effect = ask
        coach = Mock(side_effect=[f"提示情報{i}" for i in range(6)])
        with patch("coaching.menu_for", wraps=c.menu_for) as menus:
            history = c.train(log, coach, "unit")
            self.assertEqual(menus.call_count, 6)
            self.assertTrue(all("/train/" in x.args[0] for x in menus.call_args_list))
        self.assertEqual(len(history["rounds"]), 3)
        self.assertEqual(coach.call_count, 6)
        self.assertEqual(len(history["methods"]), 8)
        self.assertEqual(history["methods"]["live3"], "新しい手順")
        self.assertEqual(history["methods"]["private3"], "元の手順")
        calls = log.ask.call_args_list
        self.assertEqual(len(set(x.args[0] for x in calls)), len(calls))
        for call in calls:
            key, _, msg = call.args
            if "/private/" in key:
                self.assertNotIn("提示情報", msg)
            if "/reset/" in key:
                for i in range(4):
                    self.assertNotIn(f"提示情報{i}", msg)
            if key.endswith("/update"):
                self.assertIn("正解数の実測値", msg)
        for i in range(1, 4):
            for arm in ("live", "private"):
                self.assertEqual(sum(f"/{arm}/{i}/" in x.args[0] for x in calls), 10)

    def test_failed_update_retains_previous_method(self):
        import coaching as c

        log = Mock()
        log.ask.side_effect = (
            lambda key, seed, msg, **kw: kw["programs"][0]
            if "programs" in kw
            else ("不適切な例123" if key.endswith("/update") else "元の手順")
        )
        history = c.train(log, lambda msg: "返信", "unit")
        self.assertEqual(set(history["methods"].values()), {"元の手順"})
        self.assertFalse(history["rounds"][0]["live"]["accepted"])

    def test_scoring_rule_and_persistence_are_independent(self):
        import coaching as c

        means = dict(
            initial=0.7, private3=0.71, reset=0.76, live1=0.71, live2=0.74, live3=0.76
        )
        self.assertEqual(c.gates(means), dict(coaching=True, accumulation=False))
        means["reset"] = 0.71
        self.assertTrue(c.gates(means)["accumulation"])
