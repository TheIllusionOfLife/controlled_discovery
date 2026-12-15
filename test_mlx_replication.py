import unittest
from types import SimpleNamespace

from mlx_replication import decode, enum_steps


class DecoderTests(unittest.TestCase):
    def test_canonical_json_only_has_one_free_position(self):
        def encode(s):
            return list(map(ord, s))

        steps = enum_steps("CHB", encode, 106)
        self.assertEqual(steps, ((34,), (67, 72, 66), (34,), (106,)))
        self.assertNotIn(65, steps[1])
        with self.assertRaises(ValueError):
            enum_steps("AB", lambda _: [0, 1], 106)
        with self.assertRaises(ValueError):
            enum_steps("", encode, 106)

    def test_decode_rejects_unavailable_or_truncated_choices(self):
        def run(text, choices=None, reason="stop", n=4, formulas=False):
            response = SimpleNamespace(
                text=text, finish_reason=reason, generation_tokens=n
            )
            return decode([response], choices, formulas)

        self.assertEqual(run('"C"', "BC"), ("C", {"output_tokens": 4}))
        for text in ['"A"', '"BC"', "null", "B"]:
            with self.assertRaises(ValueError):
                run(text, "BC")
        for choices in ["BC", None]:
            with self.assertRaises(ValueError):
                run('"B"', choices, "length", 8)
        with self.assertRaises(ValueError):
            run("x+", None, "length", 160)
        self.assertEqual(
            run("x+", None, "length", 160, True),
            ("", {"output_tokens": 160, "truncated_response": "x+"}),
        )
