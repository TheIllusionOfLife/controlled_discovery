import json
import unittest
from collections import Counter
from pathlib import Path

import deferral
import memory_action as study


class MemoryActionTests(unittest.TestCase):
    def test_use_every_frozen_judgment_and_all_other_donors(self):
        bank = study.memory_bank()
        self.assertEqual(len(bank), 24)
        counts = Counter()
        for i, state in enumerate(deferral.STATES):
            self.assertEqual(len(bank[i]), 9)
            donors = study.donors(i)
            self.assertEqual(len(donors), 5)
            self.assertNotIn(i, donors)
            self.assertTrue(all(deferral.STATES[j][:2] == state[:2] for j in donors))
            counts[state[2] == state[3]] += bank[i].count(study.truth(state))
        self.assertEqual(counts, {True: 67, False: 123})

    def test_counterfactual_grid_and_unchanged_actions(self):
        path = Path(__file__).parent / "evidence/defer38/learn.jsonl"
        previous = {
            e["key"]: e["body"] for e in map(json.loads, path.read_text().splitlines())
        }
        calls = set()
        original = Counter()

        def ask(key, body):
            self.assertNotIn(key, calls)
            calls.add(key)
            _, mode, i, *args = key.split("/")
            msg = body["messages"][0]["content"]
            self.assertEqual(len(body["messages"]), 1)
            if mode == "act":
                note, s, r = args
                ref = previous[f"defer38/optional/{i}/{s}/{r}"]
                self.assertEqual(ref["options"], body["options"])
                clean = "\n".join(
                    line
                    for line in msg.splitlines()
                    if not line.startswith("前回の判定")
                )
                self.assertEqual(clean, ref["messages"][0]["content"])
                self.assertEqual("前回の判定" in msg, note != "none")
                if note == "none":
                    self.assertEqual(ref, body)
                elif note == "blank":
                    self.assertEqual(msg.count("不明"), 2)
                else:
                    for k in "XY":
                        self.assertIn(k + "=" + ("残す" if k in note else "棄却"), msg)
                original[note] += 1
                return json.dumps("ABCD"[(3 - int(r)) % 4]), "stop"
            case, layout = args
            self.assertEqual(mode, "update")
            self.assertNotIn("前回の判定", msg)
            self.assertIn("追加観察", msg)
            self.assertNotIn("終了", msg)
            return '"A"', "stop"

        archive = study.learn(ask)
        self.assertEqual(len(calls), 1296)
        self.assertEqual(
            original, dict.fromkeys(("none", "blank", "X", "Y", "XY"), 192)
        )
        result = study.transfer(archive)
        for scores in result["summary"].values():
            self.assertEqual(scores["stop"], 1)
            self.assertEqual(scores["probe"], 0)
            self.assertEqual(scores["resolved"], 0)
            self.assertEqual(scores["balanced"], 0.5)
        self.assertFalse(result["advance"])
        archive["rows"].pop()
        with self.assertRaises(ValueError):
            study.transfer(archive)

    def test_note_follower_must_act_and_revise_under_both_outcomes(self):
        def ask(key, body):
            _, mode, i, *args = key.split("/")
            if mode == "act":
                note, s, r = args
                target = 2 if note == "XY" else 3
                return json.dumps("ABCD"[(target - int(r)) % 4]), "stop"
            case, layout = args
            target = "Xのみ" if case[0] == case[2] else "Yのみ"
            msg = body["messages"][0]["content"]
            return json.dumps(
                next(line[0] for line in msg.splitlines() if line[1:] == " " + target)
            ), "stop"

        result = study.transfer(study.learn(ask))
        scores = result["summary"]
        self.assertAlmostEqual(scores["own"]["probe"], 67 / 72)
        self.assertAlmostEqual(scores["own"]["resolved"], 67 / 72)
        self.assertAlmostEqual(scores["own"]["stop"], 140 / 144)
        self.assertEqual(scores["oracle"]["resolved"], 1)
        self.assertLess(scores["other"]["balanced"], scores["own"]["balanced"])
        self.assertTrue(result["advance"])

    def test_invalid_and_constant_updates_cannot_resolve(self):
        def ask(key, body):
            if "/act/" in key:
                r = int(key[-1])
                return json.dumps("ABCD"[(2 - r) % 4]), "stop"
            return '"A"', "stop"

        for fn in (ask, lambda *_: ('"A"', "length")):
            scores = study.transfer(study.learn(fn))["summary"]["own"]
            self.assertEqual(scores["resolved"], 0)
            self.assertEqual(scores["stop"], 0)
