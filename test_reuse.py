import io
import json
import unittest
from itertools import combinations

import reuse

RULE = "max(a,b)+max(c,d)"


class ReuseTests(unittest.TestCase):
    def test_matched_revision_and_retention(self):
        keys = []

        def ask(key, body):
            keys.append(key)
            if key.endswith("/question"):
                return "何を数える？", "stop"
            if key.endswith("/1") and "private" not in key:
                return RULE, "stop"
            return "0", "stop"

        prompts = []

        def coach(prompt):
            prompts.append(prompt)
            return "個別助言"

        row = reuse.learn("abcd", ask, coach)
        self.assertEqual(len(prompts), 1)
        self.assertIn("何を数える？", prompts[0])
        self.assertIn("期待", prompts[0])
        for arm in reuse.ARMS:
            self.assertEqual(sum(f"/{arm}/" in k for k in keys), 2)
        self.assertEqual(row["saved"], dict(live=RULE, static=RULE, private=None))
        self.assertEqual(row["passed"]["live"], [False, True, False])

    def test_validated_storage(self):
        rows = {k: dict(saved={a: None for a in reuse.ARMS}) for k in reuse.LAYOUTS}
        rows["abcd"]["saved"]["live"] = RULE
        archive = reuse.archive(rows)
        self.assertEqual(
            reuse.load(json.loads(json.dumps(archive)))["abcd"]["live"], RULE
        )
        archive["rules"]["abcd"]["live"] = "0"
        with self.assertRaises(ValueError):
            reuse.load(archive)
        rows["abcd"]["saved"]["live"] = "0"
        with self.assertRaises(ValueError):
            reuse.load(reuse.archive(rows))

    def test_replay_rejects_wrong_question(self):
        with self.assertRaises(ValueError):
            reuse.consult(
                io.StringIO('{"prompt":"other","reply":"answer"}\n'), True, "new"
            )

    def test_new_tasks_crossed_and_independent_scores(self):
        probes, targets = reuse.panel("abcd", 0)
        hits, separation = reuse.utilities(probes, targets)
        self.assertNotEqual(hits.index(max(hits)), separation.index(max(separation)))
        for p, h, s in zip(probes, hits, separation, strict=True):
            self.assertEqual(set(p), set("0123"))
            n = len(p)
            self.assertEqual(
                s, sum(x != y for x, y in combinations(p, 2)) / (n * (n - 1) // 2)
            )
            self.assertEqual(
                h,
                sum(
                    max(sum(p[i] == g and t[i] == v for i in range(n)) for v in "01")
                    for g in "0123"
                    for t in targets
                )
                / (n * len(targets)),
            )
        self.assertEqual(
            reuse.execute(RULE, "abcd", probes, targets), hits.index(max(hits))
        )
        self.assertIsNone(reuse.execute("1/0", "abcd", probes, targets))

    def test_use_is_optional_and_absence_falls_back(self):
        for use, tool, expected in [(True, 2, 0.8), (False, 2, 0.3), (True, None, 0.3)]:
            self.assertEqual(
                reuse.outcome([0.3, 0.1, 0.8, 0.4], 0, use, tool), expected
            )
        self.assertEqual(reuse.outcome([0, 0, 0, 1], None, False, None), 0.25)

    def test_deployment_has_two_polarities_and_no_training_history(self):
        def ask(key, body):
            self.assertNotIn("個別助言", str(body))
            seen.append(key)
            return '"A"', "stop"

        seen = []
        rules = dict(live=RULE, static=RULE, private=None)
        pair = reuse.deploy("abcd", 0, rules, ask)
        self.assertEqual(len(seen), 14)
        for row in pair:
            self.assertEqual(row["arms"]["live"]["use"].count(True), 1)
            self.assertEqual(row["arms"]["private"]["score"], row["direct"])
            self.assertEqual(
                row["arms"]["live"]["score"],
                (row["direct"] + row["arms"]["live"]["automatic"]) / 2,
            )
        self.assertEqual(
            pair[0]["arms"]["live"]["tool"], pair[1]["arms"]["live"]["tool"]
        )
