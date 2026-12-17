import unittest
from unittest.mock import Mock, patch


class ExecutionTests(unittest.TestCase):
    def test_safe_arithmetic_and_rejection(self):
        import execution as e

        env = dict(a=3, b=2, c=1, d=4)
        self.assertEqual(e.calculate("max(a,b) + max(c,d)", env), 7)
        self.assertEqual(e.calculate("a+b+c+d-min(a,b)-min(c,d)", env), 7)
        self.assertAlmostEqual(e.calculate("abs(b-a)/(c+d)", env), 0.2)
        for text in (
            "obj.x",
            "x",
            "True",
            "a**d",
            "1/0",
            "a\nb",
            "a[0]",
            "sum([a])",
            "print(1)",
            "min(a=3,b=4)",
            "9" * 1000,
        ):
            with self.assertRaises(ValueError, msg=text):
                e.calculate(text, env)

    def test_mapping_and_independent_target_oracle(self):
        import execution as e
        from human_pilot import menu_for, values

        self.assertEqual(len(set(e.LAYOUTS)), 8)
        for i in range(10):
            menu = menu_for(f"unit/{i}", 12, 2)
            for layout in e.LAYOUTS:
                a, b, c, d = layout
                program = f"max({a},{b})+max({c},{d})"
                self.assertEqual(
                    [v / 24 for v in e.apply_rule(program, menu, layout)], values(menu)
                )
        self.assertIsNone(e.apply_rule("bad", menu, e.LAYOUTS[0]))

    def test_decoder_and_observable_results(self):
        import execution as e
        from human_pilot import menu_for

        menu = menu_for("unit/paired", 8, 1)
        a = e.request(menu, "rule", "enum", 99)
        b = e.request(menu, "rule", "free", 99)
        self.assertTrue(a.pop("format"))
        self.assertEqual(a, b)
        self.assertEqual(e.read_choice("free", " B\n", "stop"), "B")
        self.assertEqual(e.read_choice("enum", '"A"', "stop"), "A")
        self.assertEqual(
            e.read_choice("table", "A=6 B=7 C=5 D=5\n選択：B", "stop"), "B"
        )
        self.assertIsNone(e.read_choice("free", "A or B", "stop"))
        self.assertIsNone(e.read_choice("free", "B", "length"))
        self.assertEqual(e.read_counts("A=6 B=7 C=5 D=5\n選択：B", 8), [6, 7, 5, 5])
        self.assertIsNone(e.read_counts("A=6 B=17 C=5 D=5\n選択：B", 8))

    def test_programs_frozen_before_menus_and_missing_output_kept(self):
        import execution as e
        from human_pilot import menu_for

        calls = []

        def ask(key, body):
            calls.append(key)
            if key.startswith("expression/"):
                return "0", "stop"
            return "", "length"

        def menus(*args):
            self.assertGreaterEqual(len(calls), 16)
            return menu_for(*args)

        with patch("execution.menu_for", side_effect=menus):
            result = e.run(ask, {"solo": "rule"}, "unit", 4)
        self.assertEqual(len(result["cases"]), 4)
        self.assertEqual(result["summary"]["solo"]["free"]["valid"], 0)
        self.assertEqual(result["summary"]["solo"]["python"]["valid"], 32)
        for case in result["cases"]:
            for mode in ("enum", "free", "table", "python"):
                self.assertAlmostEqual(
                    case["arms"]["solo"][mode]["score"], case["uniform"]
                )
        self.assertEqual(len(calls), 16 + 12)

    def test_transcript_mismatch_rejected(self):
        import execution as e
        import io

        with self.assertRaises(ValueError):
            e.exchange(io.StringIO('{"key":"other"}\n'), None, "name", {})

    def test_train_only_never_generates_held_cases(self):
        import execution as e

        log = Mock(calls=0, tokens=[0, 0])
        log.ask.side_effect = (
            lambda key, seed, msg, **kw: kw["programs"][0]
            if "programs" in kw
            else "手順"
        )
        with patch(
            "execution.menu_for", side_effect=AssertionError("early evaluation")
        ):
            training = e.exposure(log, lambda prompt: "reply", "new")
        self.assertIn("live3", training["history"]["methods"])
        self.assertNotIn("cases", training)

    def test_resume_checks_saved_prompts_and_never_redraws(self):
        import execution as e
        import io

        model = Mock()
        model.request.return_value = {
            "message": {"content": "A"},
            "done_reason": "stop",
            "prompt_eval_count": 8,
            "eval_count": 1,
        }
        saved = io.StringIO()
        self.assertEqual(e.exchange(saved, model, "first", {}), ("A", "stop"))
        model.reset_mock()
        copy = io.StringIO()
        prefix = io.StringIO(saved.getvalue())
        self.assertEqual(e.exchange(copy, model, "first", {}, prefix), ("A", "stop"))
        self.assertEqual(saved.getvalue(), copy.getvalue())
        model.request.assert_not_called()
        e.exchange(copy, model, "next", {}, prefix)
        model.request.assert_called_once()
        with self.assertRaises(ValueError):
            e.exchange(copy, model, "wrong", {}, io.StringIO(saved.getvalue()))
