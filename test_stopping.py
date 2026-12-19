import json
import unittest
from copy import deepcopy

import deferral
import stopping as study


class StoppingTests(unittest.TestCase):
    def test_matched_prompts_rotate_decisions_and_only_drop_stop(self):
        seen = {}

        def ask(key, body):
            self.assertNotIn(key, seen)
            seen[key] = body
            _, mode, i, *args = key.split("/")
            i = int(i)
            msg = body["messages"][0]["content"]
            self.assertIn(deferral.context(study.STATES[i]), msg)
            if mode in ("before", "after"):
                self.assertNotIn("追加実験の予測", msg)
                self.assertEqual("追加観察" in msg, mode == "after")
                self.assertEqual("更新後の判定" in msg, mode == "after")
                self.assertEqual(body["format"]["enum"], list("AB"))
                if mode == "after":
                    case, kept, r = args
                    self.assertIn(kept, study.prior()["rows"][i]["updates"][case])
                    self.assertIn("更新後の判定 " + study.NAMES[kept], msg)
                return '"A"', "stop"
            opts = [
                line
                for line in msg.splitlines()
                if line[:2] in ("A ", "B ", "C ", "D ")
            ]
            if mode == "pick":
                self.assertNotIn("終了", msg)
                self.assertEqual(len(opts), 3)
            return json.dumps(opts[0][0]), "stop"

        archive = study.learn(ask)
        self.assertEqual(len(seen), 1348)
        self.assertEqual(len(archive["rows"]), 24)
        for key, body in seen.items():
            if "/joint/" not in key:
                continue
            other = seen[key.replace("/joint/", "/pick/")]
            self.assertEqual(body["options"], other["options"])

            def options(req):
                return [
                    line
                    for line in req["messages"][0]["content"].splitlines()
                    if line[:2] in ("A ", "B ", "C ", "D ") and "終了" not in line
                ]

            self.assertEqual(options(body), options(other))
            self.assertEqual(
                other["format"]["enum"], [line[0] for line in options(body)]
            )
        archive["rows"].pop()
        with self.assertRaises(ValueError):
            study.transfer(archive)

    def test_perfect_choices_still_require_real_updater_and_stop_on_both_results(self):
        def ask(key, body):
            _, mode, i, *args = key.split("/")
            state = study.STATES[int(i)]
            msg = body["messages"][0]["content"]
            if mode == "joint":
                letter = next(
                    line[0] for line in msg.splitlines() if line.endswith(" 終了")
                )
            elif mode == "pick":
                letter = next(
                    line[0]
                    for line in msg.splitlines()
                    if line[:2] in ("A ", "B ", "C ", "D ")
                    and line.split()[1] != line.split()[2]
                )
            else:
                word = "終了" if mode == "after" or state[2] != state[3] else "継続"
                letter = next(
                    line[0] for line in msg.splitlines() if line[1:] == " " + word
                )
            return json.dumps(letter), "stop"

        archive = study.learn(ask)
        scores = study.transfer(archive)
        self.assertEqual(scores["split"]["probe"], 1)
        self.assertEqual(scores["split"]["stop"], 1)
        self.assertEqual(scores["joint"]["balanced"], 0.5)
        self.assertTrue(scores["advance"])
        self.assertGreater(scores["split"]["complete"], 0)
        self.assertLess(scores["split"]["complete"], 1)
        self.assertEqual(scores["split"]["complete"], scores["split"]["updated"])
        changed = deepcopy(archive)
        for row in changed["rows"]:
            for case, answers in row["after"].items():
                if "Y" in answers:
                    answers["Y"] = ["continue"] * 4
        changed["sha256"] = study.induction.digest(changed["rows"])
        revised = study.transfer(changed)
        self.assertEqual(revised["split"]["complete"], 0)
        self.assertEqual(revised["split"]["updated"], scores["split"]["updated"])

    def test_invalid_never_counts_as_stop_or_continue(self):
        result = study.transfer(study.learn(lambda *_: ('"A"', "length")))
        for arm in ("joint", "split"):
            self.assertEqual(result[arm]["balanced"], 0)
            self.assertEqual(result[arm]["complete"], 0)
        self.assertFalse(result["advance"])
