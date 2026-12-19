import json
import unittest
from collections import Counter
from pathlib import Path

import update_format as study
from memory_action_audit import read

ROOT = Path(__file__).parent / "evidence/contradiction41"


def informative(key, body):
    lines = body["messages"][0]["content"].splitlines()
    if "/raw/" in key:
        left = set("XY")
        for offset in (1, 5):
            left &= {
                line[0]
                for line in lines[offset : offset + 2]
                if line.split()[1] == lines[offset + 2].split()[1]
            }
    else:
        left = set("XY") - set(lines[1])
    answer = "両方" if len(left) == 2 else next(iter(left)) + "のみ"
    if body["format"]["enum"][0] in "ABC":
        answer = next(line[0] for line in lines[-3:] if line[2:] == answer)
    return json.dumps(answer), "stop"


class FormatTests(unittest.TestCase):
    def test_counterbalance_preserve_every_reference_and_separate_raw_histories(self):
        old = {e["key"]: e["body"] for e in read(ROOT / "only.jsonl")}
        raw = {
            e["key"]: e["body"]
            for e in read(ROOT / "learn.jsonl")
            if "/direct/" in e["key"]
        }
        seen = set()
        cells = Counter()

        def ask(key, body):
            self.assertNotIn(key, seen)
            seen.add(key)
            _, kind, i, note, r = key.split("/")
            r = int(r)
            lines = body["messages"][0]["content"].splitlines()
            if kind == "raw":
                ref = raw.pop(f"conflict41/update/{i}/{note}/direct/{r}")
                self.assertEqual(
                    lines[:8], ref["messages"][0]["content"].splitlines()[:8]
                )
                self.assertEqual(len(lines), 9)
            else:
                ref = old[f"only41/{i}/{note}/0"]
                self.assertEqual(
                    lines[:2], ref["messages"][0]["content"].splitlines()[:2]
                )
            self.assertEqual(body["options"], ref["options"])
            if kind == "code":
                if r % 3 == 0:
                    self.assertEqual(body, old[f"only41/{i}/{note}/{r // 3}"])
                self.assertEqual(body["format"]["enum"], list("ABC"))
                for pos, line in enumerate(lines[-3:]):
                    cells[i, note, pos, line[0], line[2:]] += 1
            elif kind == "schema":
                self.assertEqual(body["messages"], ref["messages"])
                self.assertNotEqual(body["format"], ref["format"])
            else:
                self.assertEqual(
                    set(body["format"]["enum"]), {"Xのみ", "Yのみ", "両方"}
                )
                if kind == "menu":
                    self.assertEqual(set(lines[-3:]), set(body["format"]["enum"]))
                elif kind == "name":
                    self.assertEqual(len(lines), 3)
            return informative(key, body)

        data = study.learn(ask)
        self.assertFalse(raw)
        self.assertEqual(len(seen), 1022)
        self.assertEqual(len(cells), 46 * 27)
        self.assertEqual(set(cells.values()), {1})
        result = study.transfer(data)
        for arm in ("code", "name", "menu"):
            self.assertEqual(result[arm]["pair_rate"], 1)
            self.assertEqual(result[arm]["consistent"], 46)
            self.assertEqual(result[arm]["own"]["pairs"], 756 if arm == "code" else 252)
        self.assertFalse(result["advance"])
        self.assertEqual(result["raw"]["pairs"], 48)
        self.assertEqual(result["raw"]["preserve"], 96)
        self.assertEqual(result["raw"]["ambiguous"], 48)
        data["rows"].clear()
        with self.assertRaises(ValueError):
            study.transfer(data)

    def test_letter_and_first_position_are_distinguishable(self):
        for option in ("letter", "first"):

            def ask(key, body):
                if "/code/" in key:
                    line = body["messages"][0]["content"].splitlines()[-3]
                    return json.dumps(line[0] if option == "first" else "A"), "stop"
                return informative(key, body)

            result = study.transfer(study.learn(ask))
            self.assertEqual(result["code"]["pair_rate"], 0)
            self.assertEqual(result["code"]["consistent"], 0)
            self.assertEqual(result["code"][option], 414)
            self.assertEqual(
                result["code"]["first" if option == "letter" else "letter"], 138
            )
            self.assertTrue(result["advance"])

    def test_capped_and_out_of_menu_never_count_as_consistent_or_correct(self):
        def invalid(key, body):
            return ('"Xのみ"', "length") if "/name/" in key else ('"D"', "stop")

        result = study.transfer(study.learn(invalid))
        self.assertFalse(result["advance"])
        for arm in ("code", "name", "menu"):
            self.assertEqual(result[arm]["consistent"], 0)
            self.assertEqual(result[arm]["pair_rate"], 0)
