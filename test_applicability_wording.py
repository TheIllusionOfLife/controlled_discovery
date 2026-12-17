import copy
import json
import unittest

import applicability
import applicability_wording as wording


class WordingTests(unittest.TestCase):
    def test_crossover_edits_only_the_tool_option(self):
        original = []

        def ask(key, body):
            original.append(dict(key=key, body=body, response='"B"', reason="stop"))
            return '"B"', "stop"

        applicability.evaluate("bcda", 0, applicability.library()["bcda"], ask)
        frozen = copy.deepcopy(original)
        treated = []

        def repeat(key, body):
            treated.append(body)
            return '"B"', "stop"

        rows = wording.paired(original, repeat)
        self.assertEqual(original, frozen)
        self.assertEqual(len(rows), 8)
        self.assertEqual(sum(r["before"] for r in rows), 4)
        self.assertTrue(all(r["before"] == r["after"] for r in rows))
        controls = [r["body"] for r in original if "/letters/" in r["key"]]
        for before, after in zip(controls, treated, strict=True):
            text = json.dumps(after, ensure_ascii=False)
            self.assertEqual(text.count(wording.NOTE), 1)
            self.assertEqual(json.loads(text.replace(wording.NOTE, "")), before)
