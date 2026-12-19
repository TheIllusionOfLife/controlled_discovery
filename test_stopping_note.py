import json
import unittest
from pathlib import Path

import stopping
import stopping_note as study


class NoteTests(unittest.TestCase):
    def test_remove_only_judgment_keep_updates_and_rescore_both_outcomes(self):
        root = Path(__file__).parent / "evidence/stopping40"
        events = [
            json.loads(line) for line in (root / "learn.jsonl").read_text().splitlines()
        ]
        controls = {}
        for e in events:
            if "/after/" not in e["key"]:
                continue
            _, _, i, case, _, g = e["key"].split("/")
            body = e["body"]
            msg = body["messages"][0]
            msg["content"] = "\n".join(
                line
                for line in msg["content"].splitlines()
                if not line.startswith("更新後の判定")
            )
            controls[i, case, g] = body

        def ask(key, body):
            _, i, case, g = key.split("/")
            self.assertEqual(body, controls.pop((i, case, g)))
            return json.dumps(
                next(
                    line[0]
                    for line in body["messages"][0]["content"].splitlines()
                    if line.endswith(" 終了")
                )
            ), "stop"

        source = json.loads((root / "learn.json").read_text())
        baseline = stopping.transfer(source)
        result = study.run(ask, source)
        self.assertFalse(controls)
        self.assertEqual(result["should_stop"]["correct"], 1152)
        self.assertEqual(result["should_continue"]["correct"], 0)
        for arm in ("joint", "split", "routed"):
            self.assertAlmostEqual(result["complete"][arm], baseline[arm]["updated"])
        self.assertEqual(stopping.transfer(source), baseline)
