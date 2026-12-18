import json
import unittest
from itertools import product

import induction
import revision as study


def response(a, b):
    return json.dumps({"甲": a, "乙": b}), "stop"


class RevisionTests(unittest.TestCase):
    def test_parse_only_complete_pairs(self):
        self.assertEqual(
            study.parse(*response("***", "0*1")), {"甲": "***", "乙": "0*1"}
        )
        for text in (
            "{}",
            "[]",
            "bad",
            '{"甲":"000","甲":"011","乙":"000"}',
            '{"甲":"000","乙":"000","x":1}',
            response("1111", "**1")[0],
            response("01*", "?00")[0],
        ):
            self.assertIsNone(study.parse(text, "stop"))
        self.assertIsNone(study.parse(*[response("***", "111")[0], "length"]))

    def test_verifier_checks_both_tools_even_when_both_should_fail(self):
        records = induction.history(induction.WORLDS[0], 0, "true")
        self.assertEqual(study.errors({"甲": "00*", "乙": "1*0"}, records), [])
        both = {"甲": "***", "乙": "***"}
        self.assertEqual(len(study.errors(both, records)), 6)
        self.assertEqual(study.decide(both, (0, 0, 0)), "自力")
        self.assertEqual(study.decide(None, (0, 0, 0)), "自力")
        narrow = {"甲": "001", "乙": "110"}
        self.assertEqual(study.errors(narrow, records), [])
        self.assertEqual(study.decide(narrow, (0, 0, 0)), "自力")
        self.assertEqual(study.decide(narrow, (1, 1, 0)), "乙")

    def test_shared_start_equal_revisions_private_context_and_first_pass(self):
        calls = {}

        def ask(key, body):
            self.assertNotIn(key, calls)
            calls[key] = body
            _, fold, w, arm, step = key.split("/")
            self.assertEqual(len(body["messages"]), 1)
            msg = body["messages"][0]["content"]
            for b in induction.split(int(fold))[1]:
                self.assertNotIn("".join(map(str, b)), msg)
            self.assertEqual("不一致件数" in msg, arm in ("count", "errors"))
            self.assertEqual("不一致一覧" in msg, arm == "errors")
            if (fold, w, arm, step) == ("0", "0", "errors", "1"):
                self.assertIn("不一致件数 6/6", msg)
                self.assertIn("101 予測=甲乙 実績=なし", msg)
                return response("001", "110")
            if (fold, w, arm, step) == ("0", "0", "errors", "2"):
                self.assertIn("不一致件数 0/6", msg)
                return response("00*", "1*0")
            return response("***", "***")

        archive = study.learn(ask)
        self.assertEqual(len(calls), 224)
        for f, w in product(range(4), range(8)):
            for t in (1, 2):
                bodies = [calls[f"revision35/{f}/{w}/{a}/{t}"] for a in study.ARMS]
                self.assertTrue(
                    all(b["options"] == bodies[0]["options"] for b in bodies)
                )
        fits = archive["rules"]["0/0"]
        self.assertEqual(fits["errors"], {"甲": "001", "乙": "110"})
        self.assertIsNone(fits["review"])
        self.assertIsNone(fits["count"])
        result = study.transfer(archive)
        self.assertEqual(len(result["rows"]), 64)
        summary = result["summary"]
        self.assertEqual(summary["errors"]["accuracy"], 0.5)
        self.assertEqual(summary["minimal"]["accuracy"], 1)
        self.assertFalse(summary["advance"])
        fits["errors"] = {"甲": "00*", "乙": "1*0"}
        with self.assertRaises(ValueError):
            study.transfer(archive)

    def test_unusable_candidates_preserve_denominator_and_cannot_be_stored(self):
        archive = study.learn(lambda *_: ("", "length"))
        self.assertEqual(study.transfer(archive)["summary"]["review"]["accuracy"], 0.5)
        archive["rules"]["0/0"]["review"] = {"甲": "***", "乙": "***"}
        archive["sha256"] = induction.digest(archive["rules"])
        with self.assertRaises(ValueError):
            study.transfer(archive)

    def test_gate_requires_both_controls_and_six_environment_wins(self):
        good = [6] * 8
        weak = [5] * 8
        self.assertTrue(study.advance(dict(errors=good, count=weak, review=weak)))
        for bad in ([4] * 5 + [6] * 3, [5] * 6 + [6] * 2):
            self.assertFalse(study.advance(dict(errors=good, count=bad, review=weak)))
            self.assertFalse(study.advance(dict(errors=good, count=weak, review=bad)))
