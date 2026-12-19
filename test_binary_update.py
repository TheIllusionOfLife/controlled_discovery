import json
import unittest
from collections import Counter
from pathlib import Path

import binary_update as study
from memory_action_audit import read


def reply(body, yes):
    lines = body["messages"][0]["content"].splitlines()
    return json.dumps(
        next(s[0] for s in lines[-2:] if s.endswith(" はい" if yes else " いいえ"))
    ), "stop"


def accurate(key, body):
    lines = body["messages"][0]["content"].splitlines()
    who = lines[8][2]
    matches = all(
        next(line.split()[1] for line in lines[j : j + 2] if line.startswith(who))
        == lines[j + 2].split()[1]
        for j in (1, 5)
    )
    return reply(body, matches if "一致" in lines[8] else not matches)


class BinaryTests(unittest.TestCase):
    def test_exact_histories_balanced_answers_and_reversed_questions(self):
        prior = Path(__file__).parent / "evidence/format42/learn.jsonl"
        raw = {e["key"]: e["body"] for e in read(prior) if "/raw/" in e["key"]}
        seen = set()
        cells = Counter()

        def ask(key, body):
            self.assertNotIn(key, seen)
            seen.add(key)
            _, i, case, kind, who, r = key.split("/")
            ref = raw[f"format42/raw/{i}/{case}/0"]
            self.assertEqual(body["options"], ref["options"])
            self.assertEqual(body["format"]["enum"], ["A", "B"])
            lines = body["messages"][0]["content"].splitlines()
            self.assertEqual(len(lines), 11)
            self.assertEqual(lines[:8], ref["messages"][0]["content"].splitlines()[:8])
            self.assertTrue(lines[8].startswith("仮説" + who + "の予測"))
            self.assertIn(
                "両方と一致" if kind == "match" else "少なくとも一方と矛盾", lines[8]
            )
            for position, line in enumerate(lines[-2:]):
                cells[i, case, kind, who, position, *line.split()] += 1
            return accurate(key, body)

        data = study.learn(ask)
        self.assertEqual(len(seen), 1280)
        self.assertEqual(len(cells), 2560)
        self.assertEqual(set(cells.values()), {1})
        scores = study.transfer(data)
        self.assertTrue(scores["advance"])
        for k in ("match", "conflict", "both"):
            self.assertEqual(scores[k]["pairs"], 64)
            self.assertEqual(scores[k]["preserve"], 128)
            self.assertEqual(scores[k]["ambiguous"], 64)
        self.assertEqual(scores["opposite_answers"], 640)
        self.assertEqual(scores["match"]["correct_flips"], 128)
        self.assertEqual(scores["conflict"]["empty"], 0)
        data["rows"].clear()
        with self.assertRaises(ValueError):
            study.transfer(data)

    def test_always_yes_and_rejecting_both_cannot_pass(self):
        result = study.transfer(study.learn(lambda k, b: reply(b, True)))
        self.assertFalse(result["advance"])
        self.assertEqual(result["match"]["ambiguous"], 64)
        self.assertEqual(result["conflict"]["empty"], 320)
        self.assertEqual(result["both"]["ambiguous"], 0)
        self.assertEqual(result["opposite_answers"], 0)

    def test_wrong_polarity_or_one_wrong_outcome_fails_pair(self):
        def ask(key, body):
            if "/conflict/" in key and key.split("/")[2] in ("010", "101"):
                return reply(body, True)
            return accurate(key, body)

        result = study.transfer(study.learn(ask))
        self.assertEqual(result["match"]["pairs"], 64)
        self.assertEqual(result["both"]["pairs"], 0)
        self.assertEqual(result["both"]["preserve"], 128)
        self.assertFalse(result["advance"])

    def test_invalid_does_not_mean_no(self):
        result = study.transfer(study.learn(lambda *_: ('"B"', "length")))
        self.assertFalse(result["advance"])
        self.assertEqual(result["opposite_answers"], 0)
        for k in ("match", "conflict"):
            self.assertEqual(result[k]["invalid"], 320)
            self.assertEqual(result[k]["empty"], 0)
            self.assertEqual(result[k]["ambiguous"], 0)
