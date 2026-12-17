import unittest
from unittest.mock import Mock, patch


class DialogueTests(unittest.TestCase):
    def run_chat(self, decision):
        import dialogue as d

        log = Mock()

        def answer(key, seed, msg, **kw):
            if key.endswith("/decision"):
                return decision
            if "programs" in kw:
                return "A"
            return "method-" + key

        log.ask.side_effect = answer
        coach = Mock(side_effect=["secret-one", "secret-two", "secret-three"])
        with patch("dialogue.menu_for", wraps=d.menu_for) as menus:
            result = d.consult(log, coach, "unit")
            self.assertEqual(menus.call_count, 4)
            self.assertTrue(
                all("/practice/" in c.args[0] for c in menus.call_args_list)
            )
        return result, log, coach

    def test_stop_is_respected_and_single_reply_is_shared(self):
        result, log, coach = self.run_chat("STOP")
        self.assertEqual(coach.call_count, 1)
        self.assertEqual(result["stop"], "model")
        self.assertEqual(result["methods"]["single"], result["methods"]["dialogue"])
        self.assertIn(result["turns"][0]["question"], coach.call_args.args[0])
        self.assertTrue(any("secret-one" in c.args[2] for c in log.ask.call_args_list))

    def test_followups_are_capped_and_controls_isolated(self):
        result, log, coach = self.run_chat("ASK")
        self.assertEqual(result["stop"], "cap")
        self.assertEqual(coach.call_count, 3)
        self.assertIn("secret-one", coach.call_args_list[1].args[0])
        self.assertIn(result["turns"][0]["method"], coach.call_args_list[1].args[0])
        self.assertNotEqual(result["methods"]["single"], result["methods"]["dialogue"])
        calls = log.ask.call_args_list
        self.assertEqual(len(set(c.args[0] for c in calls)), len(calls))
        for call in calls:
            key, _, msg = call.args
            if key.startswith("private/"):
                self.assertNotIn("secret", msg)
            if key.startswith("single/"):
                self.assertNotIn("secret-two", msg)
                self.assertNotIn("secret-three", msg)
        for arm in ("private", "dialogue"):
            self.assertEqual(
                len(
                    [
                        c
                        for c in calls
                        if c.args[0].startswith(arm + "/")
                        and c.args[0].endswith("/method")
                    ]
                ),
                3,
            )

    def test_evaluation_uses_only_the_method_and_matched_seeds(self):
        import dialogue as d

        result, log, _ = self.run_chat("ASK")
        log.reset_mock()
        evaluation = d.evaluate(log, result["methods"], "unit")
        self.assertEqual(len(evaluation["cases"]), 24)
        self.assertFalse(evaluation["signal"])
        calls = log.ask.call_args_list
        self.assertEqual(len(calls), 96)
        for i in range(0, 96, 4):
            group = calls[i : i + 4]
            self.assertEqual(len({c.args[1] for c in group}), 1)
            self.assertEqual(len({c.args[2].split("方針：")[0] for c in group}), 1)
            for call in group:
                self.assertNotIn("secret", call.args[2])
                self.assertNotIn("候補番号です。\n検査A：0", call.args[2])

    def test_reject_missing_coach_turn(self):
        import dialogue as d

        log = Mock()
        log.ask.side_effect = lambda *args, **kw: "A" if "programs" in kw else "note"
        with self.assertRaises(ValueError):
            d.consult(log, lambda msg: " ", "unit")

    def test_teachback_locks_answer_before_codex_and_retests_new_menus(self):
        import dialogue as d

        log = Mock()

        def answer(key, seed, msg, **kw):
            if "programs" in kw:
                return "B"
            if key == "work":
                return "attempt"
            return key

        log.ask.side_effect = answer

        def coach(prompt):
            self.assertEqual(log.ask.call_count, 1)
            self.assertIn("attempt", prompt)
            self.assertIn("old-rule", prompt)
            return "coach-feedback"

        result = d.teachback(log, coach, "old-rule", "unit-check")
        self.assertEqual(result["attempt"], "attempt")
        self.assertEqual(result["methods"]["initial"], "old-rule")
        self.assertEqual(len(result["evaluation"]["cases"]), 24)
        calls = log.ask.call_args_list
        self.assertEqual(
            [c.args[0] for c in calls if "coach-feedback" in c.args[2]], ["dialogue"]
        )
        self.assertEqual(calls[1].args[1], calls[2].args[1])
        self.assertTrue(
            all(c.args[0].startswith("unit-check/test/") for c in calls[3:])
        )

    def test_format_check_removes_only_worked_example(self):
        import dialogue as d

        log = Mock()
        log.ask.return_value = "A"
        saved = {
            "stream": "unit-check",
            "methods": {"private": "attempt\n手順のまとめ：\nrule"},
        }
        result = d.format_check(log, saved)
        self.assertEqual(log.ask.call_count, 24)
        self.assertEqual(len(result["cases"]), 24)
        for call in log.ask.call_args_list:
            self.assertIn("方針：rule\n", call.args[2])
            self.assertNotIn("attempt", call.args[2])
        saved["methods"]["private"] = "no delimiter"
        with self.assertRaises(ValueError):
            d.format_check(log, saved)
