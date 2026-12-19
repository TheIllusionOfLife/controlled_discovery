import json
import unittest

import hypothesis_choice as study
import simplification as prior


class ChoiceTests(unittest.TestCase):
    def test_all_menus_swaps_and_observations_share_seeds_and_hide_test(self):
        calls = {}
        blocks = prior.blocks()

        def ask(key, body):
            self.assertNotIn(key, calls)
            calls[key] = body
            _, i, arm, swap, mode, case = key.split("/")
            b = blocks[int(i)]
            msg = body["messages"][0]["content"]
            self.assertEqual(len(body["messages"]), 1)
            self.assertNotIn(b.test, msg)
            self.assertIn("X " + (b.seed if swap == "0" else b.broad), msg)
            self.assertIn("Y " + (b.broad if swap == "0" else b.seed), msg)
            self.assertEqual("X予測" in msg, arm == "table")
            if mode == "query":
                self.assertNotIn("観察結果", msg)
                self.assertEqual(body["format"]["enum"], list("ABC"))
                letter = next(k for k in "ABC" if k + " " + b.informative in msg)
                return json.dumps(letter), "stop"
            self.assertEqual(body["format"]["enum"], list("XYZ"))
            self.assertEqual(sum(p in msg for p in b.probes), 1)
            self.assertIn("観察結果", msg)
            if b.informative not in msg:
                return '"Z"', "stop"
            broad = "観察結果 成功" in msg
            if arm == "table":
                self.assertIn("X予測 " + ("失敗" if swap == "0" else "成功"), msg)
            return json.dumps("XY"[int(broad) ^ int(swap)]), "stop"

        archive = study.learn(ask)
        self.assertEqual(len(calls), 2688)
        seeds = {}
        for key, body in calls.items():
            _, i, arm, swap, mode, case = key.split("/")
            seeds.setdefault((i, mode), set()).add(body["options"]["seed"])
        self.assertTrue(all(len(values) == 1 for values in seeds.values()))
        result = study.transfer(archive)
        for summary in result["summary"].values():
            self.assertTrue(summary["advance"])
            self.assertEqual(summary["joint"], 576)
            self.assertEqual(summary["ambiguous"], 384)
            self.assertEqual(summary["both"], 192)
        archive["blocks"].pop()
        with self.assertRaises(ValueError):
            study.transfer(archive)

    def test_position_shortcuts_get_no_paired_credit(self):
        archive = study.learn(
            lambda key, _: ('"A"' if "/query/" in key else '"X"', "stop")
        )
        out = study.transfer(archive)
        for summary in out["summary"].values():
            self.assertEqual(summary["selected"], 192)
            self.assertEqual(summary["decisive"], 192)
            self.assertEqual(summary["both"], 0)
            self.assertEqual(summary["ambiguous"], 0)
            self.assertEqual(summary["joint"], 0)
            self.assertFalse(summary["advance"])

    def test_invalid_calls_never_earn_credit(self):
        archive = study.learn(lambda *_: ('"A"', "length"))
        for summary in study.transfer(archive)["summary"].values():
            self.assertEqual(summary["selected"], 0)
            self.assertEqual(summary["ambiguous"], 0)
            self.assertEqual(summary["both"], 0)
            self.assertEqual(summary["invalid"], 1344)

    def test_gate_checks_all_four_requirements(self):
        limits = dict(selected=346, both=116, ambiguous=308, joint=231)
        self.assertTrue(study.passes(limits))
        for key in limits:
            self.assertFalse(study.passes(limits | {key: limits[key] - 1}))
