import json
import unittest
from collections import Counter
from itertools import product

import simplification as study


class SimplificationTests(unittest.TestCase):
    def test_twin_worlds_and_disjoint_probe_outcomes(self):
        blocks = study.blocks()
        self.assertEqual(len(blocks), 96)
        self.assertEqual(len(set((b.seed, b.broad) for b in blocks)), 96)
        self.assertEqual(len(set(study.PATTERNS)), 81)
        for b in blocks:
            self.assertEqual(len(b.records), 4)
            self.assertEqual(len(set(b.probes)), 3)
            self.assertFalse(set(b.records) & set(b.probes))
            self.assertNotIn(b.test, set(b.records) | set(b.probes))
            self.assertEqual(b.seed.count("*"), 1)
            self.assertEqual(b.broad.count("*"), 2)
            fits = [
                p
                for p in study.PATTERNS
                if all(study.match(p, x) == y for x, y in b.records.items())
            ]
            self.assertCountEqual(fits, [b.seed, b.broad])
            diff = [
                x
                for x in map("".join, product("01", repeat=4))
                if study.match(b.seed, x) != study.match(b.broad, x)
            ]
            self.assertCountEqual(diff, [b.test, b.informative])
            self.assertIn(b.informative, b.probes)

    def test_shared_evidence_all_counterfactuals_and_position_balance(self):
        calls = {}
        blocks = study.blocks()

        def ask(key, body):
            self.assertNotIn(key, calls)
            calls[key] = body
            msg = body["messages"][0]["content"]
            self.assertEqual(len(body["messages"]), 1)
            if key.startswith("prior36/"):
                return "bad", "length"
            _, i, mode, suffix = key.split("/")
            b = blocks[int(i)]
            self.assertNotIn(b.test, msg)
            if mode == "query":
                for probe in b.probes:
                    self.assertIn(probe, msg)
                return '"A"', "stop"
            if mode == "observe":
                self.assertEqual(sum(x in msg for x in b.probes), 1)
                return json.dumps(
                    b.broad if "追加観察 " + b.informative + " 成功" in msg else b.seed
                ), "stop"
            self.assertFalse(any(x in msg for x in b.probes))
            return json.dumps(b.seed), "stop"

        archive = study.learn(ask)
        self.assertEqual(len(calls), 896)
        for i, b in enumerate(blocks):
            self.assertEqual(
                Counter(archive["blocks"][i]["choices"]), Counter(b.probes)
            )
        result = study.transfer(archive)
        self.assertEqual(result["prior"]["simplify"]["correct"], 38)
        self.assertEqual(result["prior"]["simplify"]["accepted"], 0)
        stats = result["summary"]
        self.assertEqual(stats["chosen"]["exact"], stats["random"]["exact"])
        self.assertAlmostEqual(stats["random"]["exact"], 2 / 3)
        self.assertEqual(stats["diagnostic"]["exact"], 1)
        self.assertEqual(stats["simplify"]["exact"], 0.5)
        self.assertEqual(stats["chosen"]["narrow"], 1)
        self.assertAlmostEqual(stats["chosen"]["broad"], 1 / 3)
        self.assertFalse(result["advance"])
        archive["blocks"][0]["choices"][0] = "9999"
        with self.assertRaises(ValueError):
            study.transfer(archive)

    def test_oracle_query_and_invalid_rules(self):
        blocks = study.blocks()

        def ask(key, body):
            if key.startswith("prior36/"):
                return "{}", "stop"
            _, i, mode, _ = key.split("/")
            b = blocks[int(i)]
            msg = body["messages"][0]["content"]
            if mode == "query":
                letter = next(c for c in "ABC" if f"{c} {b.informative}" in msg)
                return json.dumps(letter), "stop"
            if mode == "observe" and b.informative in msg:
                return json.dumps(
                    b.broad if "追加観察 " + b.informative + " 成功" in msg else b.seed
                ), "stop"
            return '"****"', "length"

        result = study.transfer(study.learn(ask))
        self.assertEqual(result["summary"]["chosen"]["exact"], 1)
        self.assertEqual(result["summary"]["review"]["exact"], 0)
        self.assertEqual(result["summary"]["review"]["held_out"], 0)
        self.assertEqual(result["summary"]["chosen"]["both"], 1)
        self.assertTrue(result["advance"])
