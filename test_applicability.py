import json
import unittest
from collections import Counter

import applicability as study
import reuse


class ApplicabilityTests(unittest.TestCase):
    def test_only_verified_coached_rules_and_new_panels(self):
        rules = study.library()
        self.assertEqual(set(rules), {"bcda", "cbad", "cdab", "dabc", "dcba"})
        old = {tuple(reuse.panel(k, i)[0]) for k in reuse.LAYOUTS for i in range(3)}
        held = set()
        for k, rule in rules.items():
            for i in range(4):
                probes, targets = study.fresh(k, i)
                self.assertNotIn(tuple(probes), old | held)
                held.add(tuple(probes))
                p, s = reuse.utilities(probes, targets)
                self.assertEqual(
                    reuse.execute(rule, k, probes, targets), p.index(max(p))
                )
                self.assertNotEqual(p.index(max(p)), s.index(max(s)))
                self.assertEqual(study.pairs(k, probes), [round(171 * x) for x in s])

    def test_purpose_has_two_tasks_and_no_documentation(self):
        prompts = []

        def ask(key, body):
            prompts.append(body["messages"][0]["content"])
            return '"予測"', "stop"

        rows = study.identify("bcda", study.library()["bcda"], ask)
        self.assertEqual(len(rows), 4)
        self.assertEqual(sum(r["correct"] for r in rows), 2)
        self.assertTrue(all(study.DOC not in p for p in prompts))
        self.assertEqual(len(set(prompts)), 4)

    def test_action_order_and_letter_are_independent(self):
        prompts = {}

        def ask(key, body):
            prompts[key] = body["messages"][0]["content"]
            labels = body["format"]["enum"]
            return json.dumps(
                "A" if "A" in labels else "一致" if "一致" in labels else "実行"
            ), "stop"

        rows = study.evaluate("bcda", 0, study.library()["bcda"], ask)
        self.assertEqual(len(rows), 2)
        for row in rows:
            self.assertEqual(row["letters"], [True, True, False, False])
            self.assertEqual(row["words"], [True, True])
            self.assertEqual(row["fit"], dict(code=True, control=True, documented=True))
            self.assertEqual(row["direct"], 0)
        self.assertEqual(len(prompts), 24)
        self.assertEqual(len(set(prompts.values())), 24)
        for key, prompt in prompts.items():
            if "/letters/" in key:
                assigned, position = map(int, key.split("/")[-2:])
                self.assertIn(
                    "AB"[assigned] + " 保存", prompt.splitlines()[-2 + position]
                )
            if key.endswith("/carry"):
                self.assertIn("先の判定は「一致」", prompt)
            if key.endswith("/invert"):
                self.assertIn("先の判定は「不一致」", prompt)
            if key.endswith("/code") or key.endswith("/control"):
                self.assertNotIn(study.DOC, prompt)

    def test_invalid_is_never_a_correct_rejection_or_granted_tool(self):
        def ask(key, body):
            return '"実行"', "length"

        rows = study.evaluate("bcda", 0, study.library()["bcda"], ask)
        for row in rows:
            self.assertIsNone(row["fit"]["documented"])
            self.assertEqual(row["letters"], [None] * 4)
            self.assertEqual(row["scores"]["words"], row["scores"]["direct"])
        results = study.summarize(rows)
        self.assertEqual(results["fit"]["documented"]["correct"], 0)

    def test_always_select_second_cannot_pass(self):
        def ask(key, body):
            msg = body["messages"][0]["content"]
            if "/letters/" in key:
                return json.dumps(msg.splitlines()[-1][0]), "stop"
            return json.dumps(body["format"]["enum"][0]), "stop"

        rows = study.evaluate("bcda", 0, study.library()["bcda"], ask)
        self.assertEqual(
            Counter(tuple(r["letters"]) for r in rows), {(False, True, False, True): 2}
        )
        stats = study.summarize(rows)
        self.assertEqual(stats["letters_by_slot"], [0, 2, 0, 2])
        self.assertFalse(stats["advance"]["letters"])
        self.assertFalse(stats["advance"]["words"])
