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


class ComparisonTests(unittest.TestCase):
    def test_panel_requires_identical_prompts_seeds_and_option_order(self):
        from mlx_replication import compare_calibration

        base = dict(prompt="probe", seed=1, enum="BA", choice="A", latency_ns=300)
        other = base | dict(choice="B", latency_ns=100)
        self.assertEqual(
            compare_calibration([base, base], [base, other]),
            dict(pairs=2, same_choice=1, mlx_faster=1),
        )
        for changed in [dict(prompt="new"), dict(enum="AB"), dict(seed=2)]:
            with self.assertRaises(ValueError):
                compare_calibration([base], [other | changed])
        with self.assertRaises(ValueError):
            compare_calibration([base], [])

    def test_timing_counts_only_measured_calls(self):
        from mlx_replication import timing

        measurement = dict(input_tokens=120, output_tokens=4, latency_ns=900)
        self.assertEqual(
            timing([measurement, measurement]),
            dict(
                calls=2,
                input_tokens=240,
                output_tokens=8,
                latency_ns=1800,
                median_ns=900,
            ),
        )
        for field in measurement:
            with self.assertRaises(ValueError):
                timing([measurement | {field: 0}])

    def test_replay_rejects_wrong_weight_and_budget(self):
        from mlx_replication import validate_run, WEIGHTS, VERSION

        hashes = {f"model-{i}.safetensors": v for i, v in enumerate(WEIGHTS)}
        metadata = dict(sha256=hashes, packages={"mlx-lm": "0.31.2"}, load_ns=1)
        row = dict(
            model_version=VERSION, role="choose", input_tokens=150, output_tokens=4
        )
        validate_run(metadata, [row])
        for changes in [
            dict(model_version="other"),
            dict(input_tokens=3900),
            dict(output_tokens=3),
            dict(output_tokens=161, role="rule"),
        ]:
            with self.assertRaises(ValueError):
                validate_run(metadata, [row | changes])
        with self.assertRaises(ValueError):
            validate_run(metadata | dict(sha256={}), [row])


class CacheTests(unittest.TestCase):
    def test_prefix_ends_before_the_menu_and_must_match_tokens(self):
        from mlx_replication import instruction_prefix

        class Tokenizer:
            def apply_chat_template(self, messages, **kwargs):
                return "<user>" + messages[0]["content"] + "<model>"

            def encode(self, text, **kwargs):
                return list(map(ord, text))

        t = Tokenizer()
        prefix = "<user>Task\nField notes: count\n"
        keys = []
        for menu in ("A:00 B:01", "B:11 A:00"):
            prompt = "Task\nField notes: count\n" + menu
            keys.append(
                instruction_prefix(t, prompt, t.encode(prefix + menu + "<model>"))
            )
        self.assertEqual(keys, [tuple(t.encode(prefix))] * 2)
        with self.assertRaises(ValueError):
            instruction_prefix(t, prompt, [1, 2, 3])

    def test_caching_does_not_consume_the_menu_or_skip_setup_cost(self):
        from mlx_replication import cache_stats

        rows = [
            dict(method=m, input_tokens=120, prefix_tokens=80, built_prefix=build)
            for build in [True, False]
            for m in ("abstract", "concrete", "goal")
        ]
        self.assertEqual(cache_stats(rows), dict(builds=3, reused_tokens=240))
        for change in (
            dict(prefix_tokens=120),
            dict(built_prefix=False),
            dict(prefix_tokens=79),
        ):
            with self.assertRaises(ValueError):
                cache_stats([rows[0] | change] + rows[1:])
