import unittest
from copy import deepcopy
from pathlib import Path

import single_words as study
from memory_action_audit import read
from test_single_update import accurate, answer


class WordsTests(unittest.TestCase):
    def test_change_only_question_or_vocabulary_keep_seed_and_layout(self):
        root = Path(__file__).parent / "evidence/single44"
        controls = {}
        for e in read(root / "learn.jsonl"):
            _, arm, case, kind, r = e["key"].split("/")
            if arm != "single":
                continue
            for v in ("original", "neutral") if case[0] == "0" else ("original",):
                for mode in ("base", "words"):
                    body = deepcopy(e["body"])
                    msg = body["messages"][0]
                    lines = msg["content"].splitlines()
                    if v == "neutral":
                        lines[0] = lines[0].replace("失敗", "甲").replace("成功", "乙")
                        lines[1] = lines[1].replace("失敗", "甲").replace("成功", "乙")
                    if mode == "words":
                        predicate = "同じですか" if kind == "match" else "異なりますか"
                        lines[2] = (
                            "予測欄と観察結果欄に書かれた語は"
                            + predicate
                            + "。記号だけで回答。"
                        )
                    msg["content"] = "\n".join(lines)
                    controls[f"words44/{v}/{mode}/single/{case}/{kind}/{r}"] = body
        self.assertEqual(len(controls), 192)

        def ask(key, body):
            self.assertEqual(controls.pop(key), body)
            if "/original/base/" in key:
                return answer(body, True)
            return accurate(key, body)

        result = study.run(ask)
        self.assertFalse(controls)
        for group in ("original/words", "neutral/base", "neutral/words"):
            self.assertEqual(
                result[group]["single"]["pairs"], 32 if "neutral" in group else 64
            )
            self.assertEqual(
                result[group]["single"]["preserve"], 64 if "neutral" in group else 128
            )
        self.assertEqual(result["original/base"]["single"]["pairs"], 0)
        self.assertEqual(result["original/words"]["outcome"], 32)
        self.assertEqual(result["original/words"]["color"], 32)
        self.assertEqual(result["original/words"]["model"]["pairs"], 64)

    def test_capped_answers_fail_every_path(self):
        result = study.run(lambda *_: ('"A"', "length"))
        self.assertEqual(result["invalid"], 192)
        self.assertEqual(result["original/words"]["model"]["pairs"], 0)
        self.assertEqual(result["neutral/base"]["single"]["ambiguous"], 0)
