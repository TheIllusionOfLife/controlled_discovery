import unittest


class CountFormatTests(unittest.TestCase):
    def test_rewrite_only_expression_and_keep_prompt_and_seed_matched(self):
        import count_format as f

        row = dict(
            prompt="背景。次の加算結果を答えてください：3+4整数のみ。",
            seed=13,
            programs=["3", "4", "7"],
        )
        request = f.payload(row, False, False)
        self.assertNotIn("format", request)
        self.assertEqual(request["messages"][0]["content"], row["prompt"])
        self.assertEqual(request["options"]["seed"], 13)
        self.assertEqual(request["options"]["temperature"], 0)
        formatted = f.payload(row, True, True)
        self.assertEqual(formatted["format"]["enum"], row["programs"])
        self.assertEqual(
            formatted["messages"][0]["content"],
            "背景。次の加算結果を答えてください：\n3 + 4 = ?\n整数のみ。",
        )
        self.assertEqual(formatted["options"], request["options"])

    def test_strict_integer_and_no_cherry_picking(self):
        import count_format as f

        self.assertEqual(f.parse(" 12\n", "stop"), 12)
        for text in ("3+9=12", "12です", "12\n3"):
            self.assertIsNone(f.parse(text, "stop"))
        self.assertIsNone(f.parse("12", "length"))
