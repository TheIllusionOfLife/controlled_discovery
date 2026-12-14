import json
from collections import Counter
from itertools import permutations
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from discovery import Recorder, canonical, examples, layout, render
from experience import (
    ARMS,
    BLOCKS,
    decision_prompts,
    explain_prompt,
    fit,
    representatives,
    summarize,
    votes,
)
from growth import revise
from longitudinal import course
from search_control import direction


class ExperienceTests(unittest.TestCase):
    def test_balanced_fresh_blocks(self):
        self.assertEqual(len(BLOCKS), 48)
        self.assertGreater(min(BLOCKS), 1487)
        self.assertEqual(
            Counter(map(layout, BLOCKS)), {p: 2 for p in permutations(range(4))}
        )
        self.assertEqual(len(set(tuple(course(b)) for b in BLOCKS)), 6)

    def test_statistical_learner_ranks_within_menu_only(self):
        a = ((1, 0, 0, 0), 5)
        b = ((2, 0, 0, 0), 7)
        c = ((4, 0, 0, 0), 1)
        packet = [a, b] + [a] * 6 + [c] * 8
        self.assertEqual(votes(packet, (1, 0, 0, 0)), 7)
        self.assertEqual(votes(packet, (-1, 0, 0, 0)), -7)
        self.assertEqual(votes(packet, (0, 0, 0, 0)), 0)
        with self.assertRaises(ValueError):
            votes(packet[:-1], (1, 0, 0, 0))

    def test_ranker_has_complete_tie_broken_space(self):
        b = BLOCKS[0]
        rules = representatives(b)
        self.assertEqual(len({direction(canonical(b, w)) for w in rules}), 97)
        self.assertEqual(len(rules), 97)
        self.assertEqual(representatives(b), rules)
        self.assertEqual(fit(b, [((1, 1, 1, 1), 1)] * 16), rules[0])
        packet = examples(b, 0, 0)
        self.assertEqual(
            votes(packet, fit(b, packet)), max(votes(packet, w) for w in rules)
        )

    def test_memory_channels_are_isolated(self):
        b = BLOCKS[0]
        packets = [examples(b, f, s) for f, s in course(b)]
        retained = (1, 1, -2, -3)
        rejected = (-2, 0, 1, 0)
        history = [dict(before=None, after=0.75, proposal=retained, kept=retained)]
        history += [dict(before=0.75, after=0.6, proposal=rejected, kept=retained)] * 4
        options = decision_prompts(packets, history, "try the opposite", (2, -1, 3, -2))
        current = render(packets[-1], "real")
        for text in options.values():
            self.assertTrue(text.endswith(current))
        self.assertEqual(options["none"], revise(b, course(b)[5][0], None, source=1))
        self.assertEqual(
            options["retained"], revise(b, course(b)[5][0], retained, source=1)
        )
        self.assertIn(str(list(rejected)), options["outcomes"])
        self.assertIn(str(list(rejected)), explain_prompt(history))
        self.assertNotIn(current, explain_prompt(history))
        self.assertEqual(options["observations"].count("reward="), 96)
        self.assertIn(render(packets[0], "shuffled"), options["scrambled"])
        for arm, text in options.items():
            self.assertEqual("try the opposite" in text, arm == "explanation")
            self.assertEqual(str(list(rejected)) in text, arm == "outcomes")
            self.assertEqual(render(packets[0], "real") in text, arm == "observations")
            self.assertEqual("[2, -1, 3, -2]" in text, arm == "hybrid")

    def test_text_recording_checks_prompt_and_mode(self):
        with TemporaryDirectory() as tmp:
            path = Path(tmp) / "test"
            path.touch()
            with Recorder(path, True) as reader:
                version = reader.version
            row = dict(
                key="k",
                seed=5,
                prompt="why",
                model_version=version,
                mode="note",
                response="Keep trying.",
                input_tokens=16,
                output_tokens=4,
            )
            path.write_text(json.dumps(row) + "\n")
            with Recorder(path, True) as log:
                self.assertEqual(log.ask("k", 5, "why", note=True), "Keep trying.")
                self.assertEqual(log.tokens, [16, 4])
            for message, note in [("why", False), ("different", True)]:
                with self.assertRaises(ValueError), Recorder(path, True) as log:
                    log.ask("k", 5, message, note=note)

    def test_primary_requires_gain_against_both_controls(self):
        rows = [
            dict(
                block=b,
                arm=a,
                accuracy=0.7 + (0.03 if a in ("observations", "scrambled") else 0),
            )
            for b in BLOCKS
            for a in ARMS
        ]
        self.assertFalse(summarize(rows)["memory_supported"])
        for r in rows:
            if r["arm"] == "scrambled":
                r["accuracy"] = 0.7
        self.assertTrue(summarize(rows)["memory_supported"])
        for bad in (rows[:-1], rows + rows[:1]):
            with self.assertRaises(ValueError):
                summarize(bad)
