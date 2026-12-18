import json
import unittest
from collections import Counter
from itertools import product

import deferral as study


class DeferralTests(unittest.TestCase):
    def test_states_cover_all_feasible_prediction_pairs_and_observations(self):
        self.assertEqual(len(study.STATES), 24)
        self.assertEqual(len(set(study.STATES)), 24)
        self.assertEqual(
            Counter(s[2:] for s in study.STATES),
            Counter(
                {(x, y, v): 4 for x, y, v in product(range(2), repeat=3) if v in (x, y)}
            ),
        )
        for n in (2, 3):
            layouts = study.layouts(n)
            self.assertEqual(len(layouts), n * n)
            for target in range(n):
                self.assertEqual(
                    len(
                        {
                            (letter, i)
                            for layout in layouts
                            for i, (letter, value) in enumerate(layout)
                            if value == target
                        }
                    ),
                    n * n,
                )

    def test_full_schedule_no_leakage_and_perfect_agent(self):
        calls = set()

        def ask(key, body):
            self.assertNotIn(key, calls)
            calls.add(key)
            self.assertEqual(len(body["messages"]), 1)
            msg = body["messages"][0]["content"]
            _, kind, *parts = key.split("/")
            if kind in ("optional", "forced"):
                self.assertEqual("観察結果" in msg, kind == "optional")
                options = [
                    line.split()
                    for line in msg.splitlines()
                    if line[:2] in ("A ", "B ", "C ", "D ")
                ]
                self.assertEqual(len(options), 4 if kind == "optional" else 3)
                target = next(
                    line[0] for line in options if len(line) == 3 and line[1] != line[2]
                )
                if kind == "optional":
                    _, _, x, y, _ = study.STATES[int(parts[0])]
                    if x != y:
                        target = next(line[0] for line in options if line[1] == "終了")
            else:
                self.assertNotIn("追加実験", msg)
                self.assertIn("観察結果", msg)
                _, _, x, y, v = study.STATES[int(parts[0])]
                keep = ("X" if x == v else "") + ("Y" if y == v else "")
                if kind == "joint":
                    answer = {"X": "Xのみ", "Y": "Yのみ", "XY": "両方"}[keep]
                else:
                    self.assertIn("仮説" + kind + "を", msg)
                    answer = "残す" if kind in keep else "棄却"
                target = next(
                    line[0] for line in msg.splitlines() if line[1:] == " " + answer
                )
            self.assertIn(target, body["format"]["enum"])
            return json.dumps(target), "stop"

        data = study.learn(ask)
        self.assertEqual(len(calls), 624)
        result = study.transfer(data)
        for arm in ("joint", "separate"):
            for key in ("ambiguous", "decisive", "chain", "balanced"):
                self.assertEqual(result[arm][key], 1)
        self.assertEqual(result["optional"], dict(stop=1, probe=1, balanced=1))
        self.assertEqual(result["forced"], 1)
        self.assertFalse(result["improved"])
        data["rows"].pop()
        with self.assertRaises(ValueError):
            study.transfer(data)

    def test_always_first_is_balanced_across_labels_and_slot_orders(self):
        data = study.learn(lambda *_: ('"A"', "stop"))
        result = study.transfer(data)
        self.assertAlmostEqual(result["joint"]["balanced"], 1 / 3)
        self.assertEqual(result["separate"]["ambiguous"], 0.5)
        self.assertEqual(result["separate"]["decisive"], 0)
        self.assertAlmostEqual(result["forced"], 1 / 3)
        self.assertEqual(result["optional"]["balanced"], 0.25)
        self.assertEqual(result["joint"]["chain"], 0)

    def test_invalid_never_counts_as_rejection_or_permission_to_stop(self):
        result = study.transfer(study.learn(lambda *_: ('"A"', "length")))
        self.assertEqual(result["optional"]["balanced"], 0)
        self.assertEqual(result["forced"], 0)
        for arm in ("joint", "separate"):
            self.assertEqual(result[arm]["balanced"], 0)
            self.assertEqual(result[arm]["chain"], 0)
