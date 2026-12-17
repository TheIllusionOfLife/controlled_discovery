import unittest
from unittest.mock import Mock


class CountCheckTests(unittest.TestCase):
    def test_stages_keep_the_same_expected_total(self):
        import count_check as c

        menu = (["1100", "1010", "1000", "0111"], ["1100", "1010"])
        self.assertEqual(c.groups(menu, 0), [(2, 0), (0, 2), (1, 1), (1, 1)])
        self.assertEqual(c.groups(menu, 2), [(1, 0), (1, 2), (1, 0), (1, 2)])
        prompts = c.hints(c.groups(menu, 0))
        self.assertIn("2+2+1+1", prompts["add"])
        self.assertIn("6", prompts["copy"])
        self.assertNotIn("6", prompts["groups"])
        self.assertFalse(any(x.isdigit() for x in prompts["clarify"]))

    def test_options_seeds_and_token_caps_match_observation(self):
        import count_check as c

        log = Mock()
        log.ask.side_effect = lambda key, seed, msg, programs: programs[-1]
        summary = c.study(log, "mock", "method")
        self.assertEqual(len(summary["rows"]), 48)
        self.assertEqual(log.ask.call_count, 192)
        for i in range(0, 192, 4):
            calls = log.ask.call_args_list[i : i + 4]
            self.assertEqual(len({x.args[1] for x in calls}), 1)
            self.assertEqual(len({tuple(x.kwargs["programs"]) for x in calls}), 1)
            self.assertTrue(all("method" in x.args[2] for x in calls))
