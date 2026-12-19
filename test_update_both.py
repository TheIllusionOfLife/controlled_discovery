import json
import unittest
from pathlib import Path

import update_both as study
import update_format
from memory_action_audit import read
from test_update_format import informative


class BothTests(unittest.TestCase):
    def test_only_rename_both_and_rescore_without_changing_primary(self):
        root = Path(__file__).parent / "evidence/format42"
        controls = {}
        for e in read(root / "learn.jsonl"):
            _, kind, i, case, r = e["key"].split("/")
            if kind not in ("name", "raw"):
                continue
            menu = e["body"]["format"]["enum"]
            menu[menu.index("両方")] = "XとY"
            controls[f"both42/{kind}/{i}/{case}/{r}"] = e["body"]
        self.assertEqual(len(controls), 378)

        def ask(key, body):
            self.assertEqual(body, controls.pop(key))
            answer, reason = informative(key, body)
            return json.dumps(json.loads(answer).replace("両方", "XとY")), reason

        result = study.run(ask)
        self.assertFalse(controls)
        self.assertEqual(result["name"]["correct"], 138)
        self.assertEqual(result["name"]["pairs"], 24)
        self.assertEqual(result["raw"]["pairs"], 48)
        self.assertEqual(result["raw"]["preserve"], 96)
        self.assertEqual(result["raw"]["ambiguous"], 48)
        self.assertEqual(result["changes"]["name"], 87)
        archived = json.loads((root / "learn.json").read_text())
        self.assertEqual(update_format.transfer(archived)["name"]["pairs"], 0)

    def test_truncated_responses_are_excluded(self):
        result = study.run(lambda *_: ('"XとY"', "length"))
        self.assertEqual(result["raw"]["invalid"], 240)
        self.assertEqual(result["name"]["invalid"], 138)
        self.assertEqual(result["raw"]["ambiguous"], 0)
