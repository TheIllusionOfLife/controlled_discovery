import json
import unittest
from pathlib import Path

import contradiction as study
from deferral_audit import display


def choose(body, label):
    opts, _ = display(dict(body=body, response='""', reason="stop"))
    return json.dumps(next(k for k, v in opts.items() if v == label)), "stop"


def perfect(key, body):
    lines = body["messages"][0]["content"].splitlines()
    if "/check/" in key:
        wrong = [
            line[0] for line in lines[1:3] if line.split()[1] != lines[3].split()[1]
        ]
        return choose(body, wrong[0] + "のみ" if wrong else "なし")
    if "/direct/" in key or "/??/" in key:
        return choose(body, "両方")
    tags = lines[-5].split(" ")[1].split("、")
    left = [k for k in "XY" if all(k not in t for t in tags)]
    return choose(body, left[0] + "のみ" if len(left) == 1 else "両方")


class ConflictTests(unittest.TestCase):
    def test_frozen_direct_grid_no_leakage_and_deduplication(self):
        path = Path(__file__).parent / "evidence/memory39/learn.jsonl"
        prior = {
            tuple(e["key"].split("/")[2:]): e["body"]
            for e in map(json.loads, path.read_text().splitlines())
            if "/update/" in e["key"]
        }
        seen = set()

        def ask(key, body):
            self.assertNotIn(key, seen)
            seen.add(key)
            lines = body["messages"][0]["content"].splitlines()
            if "/check/" in key:
                self.assertEqual(len(lines), 8)
                self.assertNotIn("追加観察", lines)
            else:
                _, _, i, case, note, r = key.split("/")
                ref = prior[i, case, r]
                if note == "direct":
                    self.assertEqual(body, ref)
                else:
                    labels = dict(X="Xのみ", Y="Yのみ", N="なし")
                    labels["?"] = "不明"
                    self.assertEqual(
                        lines[8],
                        "各観察と予測が矛盾する仮説（順に） "
                        + "、".join(labels[k] for k in note),
                    )
                    self.assertEqual(
                        lines[:8] + lines[9:],
                        ref["messages"][0]["content"].splitlines(),
                    )
                    self.assertEqual(body["options"], ref["options"])
            return perfect(key, body)

        archive = study.learn(ask)
        self.assertEqual(len(seen), 72 + 3 * 80 * 3 + 32 * 3)
        result = study.transfer(archive)
        self.assertTrue(result["advance"])
        self.assertEqual(result["own"]["pairs"], 432)
        self.assertEqual(result["own"]["preserve"], 864)
        self.assertEqual(result["own"]["ambiguous"], 432)
        self.assertEqual(result["rule"]["pairs"], 432)
        self.assertEqual(result["flipped_pairs"], 0)
        self.assertEqual(result["direct"]["same"], 432)
        self.assertEqual(result["changes"]["direct"], dict(gains=432, losses=0))
        archive["checks"][0][0] = "X"
        with self.assertRaises(ValueError):
            study.transfer(archive)

    def test_independent_rotations_and_failure_to_preserve(self):
        def biased(key, body):
            if "/check/" in key and key.endswith("/0"):
                return choose(body, "なし")
            return perfect(key, body)

        result = study.transfer(study.learn(biased))
        self.assertEqual(result["rule"]["pairs"], 288)
        self.assertEqual(result["rule"]["preserve"], 576)
        self.assertFalse(result["advance"])

    def test_invalid_checks_do_not_earn_credit(self):
        def invalid(key, body):
            if "/check/" in key:
                return '"A"', "length"
            return perfect(key, body)

        result = study.transfer(study.learn(invalid))
        self.assertEqual(result["own"]["ambiguous"], 0)
        self.assertEqual(result["rule"]["ambiguous"], 0)
        self.assertEqual(result["oracle"]["pairs"], 432)
        self.assertFalse(result["advance"])
