import unittest
from unittest.mock import Mock


class RepairTests(unittest.TestCase):
    def test_only_nonexecutables_receive_one_matched_pair(self):
        import repair
        from execution import LAYOUTS

        rules = ["a"] * len(LAYOUTS)
        rules[0] = "sum(max(a,b)+max(c,d))"
        rules[1] = None
        data = dict(rules={"live3": rules}, methods={"live3": "method"})
        ask = Mock(return_value=("a+b", "stop"))
        new = repair.revise(data, ask)
        self.assertEqual(ask.call_count, 4)
        for k in ("retry", "error"):
            self.assertEqual(new[k]["live3"], ["a+b", "a+b"] + rules[2:])
        for i in (0, 2):
            pair = ask.call_args_list[i : i + 2]
            self.assertEqual(pair[0].args[1]["options"], pair[1].args[1]["options"])
            self.assertEqual(
                sum("実行診断：" in r.args[1]["messages"][0]["content"] for r in pair),
                1,
            )
        self.assertEqual(data["rules"]["live3"][0], rules[0])

    def test_diagnostics_only_reveal_execution_status(self):
        import repair

        self.assertIsNone(repair.diagnose("a+b", "abcd"))
        self.assertIn("sum", repair.diagnose("sum(a+b)", "abcd"))
        self.assertIn("一行", repair.diagnose("a\nb", "abcd"))
        self.assertIn("上限", repair.diagnose(None, "abcd"))
