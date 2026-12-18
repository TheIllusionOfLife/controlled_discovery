import json
import unittest
from copy import deepcopy

import deferral_order as study


class OrderTests(unittest.TestCase):
    def test_rotate_only_displayed_mapping_for_one_ambiguous_case_per_block(self):
        old = {r["key"]: r for r in study.originals()}
        calls = {}

        def ask(key, body):
            _, i, position = key.split("/")
            calls[key] = body
            prev = old[study.source(int(i))]["body"]
            expected = deepcopy(prev)
            msg = expected["messages"][0]
            self.assertIn("X予測 失敗 Y予測 失敗\n観察結果 失敗", msg["content"])
            parts = ["XはXのみ", "YはYのみ", "Zは両方"]
            change = (
                [parts[-1], *parts[:-1]]
                if position == "0"
                else [parts[1], parts[2], parts[0]]
                if position == "1"
                else parts
            )
            msg["content"] = msg["content"].replace("、".join(parts), "、".join(change))
            self.assertEqual(body, expected)
            return json.dumps(change[0][0]), "stop"

        result = study.run(ask)
        self.assertEqual(len(calls), 288)
        self.assertEqual(result["correct"], [96, 0, 0])
        self.assertEqual(result["same"], 0)
        self.assertEqual(result["invalid"], 0)

    def test_exact_repeat_and_invalid_responses(self):
        old = {r["key"]: r for r in study.originals()}

        def ask(key, body):
            _, i, p = key.split("/")
            source = old[study.source(int(i))]
            if p == "2":
                return source["response"], source["reason"]
            return '"Z"', "length"

        result = study.run(ask)
        self.assertEqual(result["repeat_agreement"], 96)
        self.assertEqual(result["invalid"], 192)
        self.assertEqual(result["correct"], [0, 0, result["previous_correct"]])
