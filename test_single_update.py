import json
import unittest
from collections import Counter
from copy import deepcopy

import single_update as study


def answer(body, yes):
    lines = body["messages"][0]["content"].splitlines()
    return json.dumps(
        next(s[0] for s in lines[-2:] if s.endswith(" はい" if yes else " いいえ"))
    ), "stop"


def accurate(key, body):
    lines = body["messages"][0]["content"].splitlines()
    if "/combine/" in key:
        keep = all(s.endswith(" 一致") for s in lines[:2])
    elif "/single/" in key:
        keep = lines[0].split()[1] == lines[1].split()[1]
    else:
        keep = (
            next(s.split()[1] for s in lines[1:3] if s[0] == lines[-3][2])
            == lines[3].split()[1]
        )
    return answer(body, keep if "/match/" in key else not keep)


class SingleTests(unittest.TestCase):
    def test_only_display_the_requested_evidence_and_cross_answers(self):
        seen = set()
        counts = Counter()

        def ask(key, body):
            self.assertNotIn(key, seen)
            seen.add(key)
            _, arm, case, kind, r = key.split("/")
            counts[arm] += 1
            self.assertEqual(body["format"]["enum"], ["A", "B"])
            lines = body["messages"][0]["content"].splitlines()
            self.assertEqual(len(lines), 7 if arm == "table" else 5)
            self.assertIn("一致" if kind == "match" else "矛盾", lines[-3])
            if arm == "single":
                self.assertNotIn("仮説", str(lines))
                self.assertTrue(lines[0].startswith("予測 "))
                self.assertTrue(lines[1].startswith("観察結果 "))
            if arm == "combine":
                self.assertNotIn("予測", str(lines))
                self.assertEqual(
                    [s.split()[1] for s in lines[:2]],
                    ["一致" if k == "1" else "矛盾" for k in case],
                )
            return accurate(key, body)

        data = study.learn(ask)
        self.assertEqual(counts, dict(single=64, table=384, combine=32))
        result = study.transfer(data)
        self.assertTrue(result["advance"])
        self.assertEqual(result["direct"]["both"]["pairs"], 2)
        for arm in ("single", "table", "model"):
            self.assertEqual(
                result[arm]["both"], dict(pairs=64, preserve=128, ambiguous=64)
            )
            self.assertEqual(result[arm]["match"]["empty"], 0)
        self.assertEqual(result["paired"]["direct"], dict(gains=62, losses=0))
        self.assertEqual(result["accuracy"], dict(single=64, table=384, combine=32))
        data["answers"].clear()
        with self.assertRaises(ValueError):
            study.transfer(data)

    def test_model_and_program_receive_same_fallible_comparisons(self):
        def ask(key, body):
            if "/single/" in key and key.endswith("/0"):
                return answer(body, "/match/" in key)
            return accurate(key, body)

        data = study.learn(ask)
        original = deepcopy(data)
        result = study.transfer(data)
        self.assertEqual(result["single"]["both"]["pairs"], 48)
        self.assertEqual(result["model"]["both"], result["single"]["both"])
        self.assertEqual(result["table"]["both"]["pairs"], 64)
        self.assertFalse(result["advance"])
        self.assertEqual(data, original)

    def test_combiner_can_fail_independently(self):
        result = study.transfer(
            study.learn(
                lambda k, b: answer(b, True) if "/combine/" in k else accurate(k, b)
            )
        )
        self.assertEqual(result["model"]["both"]["pairs"], 0)
        self.assertEqual(result["single"]["both"]["pairs"], 64)
        self.assertEqual(result["paired"]["model"], dict(gains=64, losses=0))

    def test_failed_comparison_invalidates_both_paths(self):
        result = study.transfer(
            study.learn(
                lambda k, b: ('"A"', "length") if "/single/" in k else accurate(k, b)
            )
        )
        for arm in ("single", "model"):
            self.assertEqual(result[arm]["match"]["invalid"], 320)
            self.assertEqual(result[arm]["both"]["pairs"], 0)
            self.assertEqual(result[arm]["both"]["ambiguous"], 0)
