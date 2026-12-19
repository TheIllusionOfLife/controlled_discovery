import json
import unittest
from pathlib import Path

import contradiction
import contradiction_only as study
from test_contradiction import perfect


class OnlyTests(unittest.TestCase):
    def test_only_remove_raw_prediction_history_keep_errors_and_seeds(self):
        root = Path(__file__).parent / "evidence/contradiction41"
        controls = {}
        for line in (root / "learn.jsonl").read_text().splitlines():
            e = json.loads(line)
            if "/update/" not in e["key"]:
                continue
            _, _, i, _, note, r = e["key"].split("/")
            if note in ("direct", "??"):
                continue
            body = e["body"]
            msg = body["messages"][0]
            lines = msg["content"].splitlines()
            msg["content"] = "\n".join(lines[:1] + lines[8:])
            self.assertEqual(controls.setdefault((i, note, r), body), body)
        self.assertEqual(len(controls), 138)

        def ask(key, body):
            _, i, note, r = key.split("/")
            self.assertEqual(controls.pop((i, note, r)), body)
            lines = body["messages"][0]["content"].splitlines()
            self.assertEqual(len(lines), 6)
            return perfect(
                key, {"messages": [{"content": "\n" * 7 + "\n".join(lines)}]}
            )

        archive = json.loads((root / "learn.json").read_text())
        original = contradiction.transfer(archive)
        result = study.run(ask, archive)
        self.assertFalse(controls)
        self.assertEqual(result["own"], original["rule"])
        self.assertEqual(result["oracle"]["pairs"], 432)
        self.assertEqual(result["oracle"]["preserve"], 864)
        self.assertEqual(result["flipped_pairs"], 0)
        self.assertEqual(original, contradiction.transfer(archive))
