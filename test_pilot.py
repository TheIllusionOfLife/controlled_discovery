import json
import tempfile
import unittest
from pathlib import Path

from benchmark import Task, generate, play, split, digest
from pilot import ARMS, Evidence, Ledger, analyze, history, query_prompt, validate


class DiscoveryTests(unittest.TestCase):
    def test_split_is_structural_and_reproducible(self):
        sets = []
        for stage in ("exposure", "development", "test"):
            tasks = [generate(stage, seed) for seed in range(40)]
            self.assertEqual(tasks, [generate(stage, seed) for seed in range(40)])
            sets.append({t.family for t in tasks})
            for t in tasks:
                self.assertEqual(len(t.laws), 8)
                self.assertEqual(len(set(t.laws)), 8)
                self.assertEqual(len(set(t.laws[i][8:] for i in range(8))), 8)
                self.assertTrue(all(len(row) == 16 for row in t.laws))
                self.assertIn(t.answer, range(8))
        self.assertEqual(len(set.union(*sets)), sum(map(len, sets)))
        self.assertGreaterEqual(len(sets[-1]), 2)
        with self.assertRaises(ValueError):
            generate("other", 1)

    def test_private_law_and_targets_never_enter_query(self):
        t = generate("test", 17)
        other = Task(t.family, t.laws, (t.answer + 1) % 8)
        self.assertEqual(t.menu(range(8), []), other.menu(range(8), []))
        menu = t.menu(range(8), [])
        self.assertEqual(set(menu), set("ABCDEFGH"))
        for i, v in enumerate(menu.values()):
            self.assertEqual(v, "".join(row[i] for row in t.laws))
        text = query_prompt(menu, "method")
        self.assertNotIn(t.family, text)
        self.assertNotIn("answer", text)
        self.assertIn("method", text)

    def test_prediction_committed_before_outcome_and_budget_is_exact(self):
        t = generate("test", 2)
        events = []
        result = play(t, lambda menu: next(iter(menu)), events.append)
        self.assertEqual(
            [e["event"] for e in events],
            ["commit", "observe", "commit", "observe", "predict"],
        )
        self.assertEqual(
            [e["probe"] for e in events if e["event"] == "commit"], ["A", "B"]
        )
        for event in events[::2]:
            self.assertNotIn("outcome", event)
        self.assertEqual(
            result["score"],
            sum(
                a == b
                for a, b in zip(
                    events[-1]["prediction"], t.laws[t.answer][8:], strict=True
                )
            )
            / 8,
        )
        with self.assertRaises(ValueError):
            play(t, lambda menu: "A", events.append)
        with self.assertRaises(ValueError):
            play(t, lambda menu: "I", events.append)

    def test_information_is_in_bits(self):
        self.assertEqual(split("0000"), 0)
        self.assertEqual(split("1001"), 1)
        self.assertAlmostEqual(split("0001"), 0.811278, places=5)

    def test_marginally_matched_histories(self):
        for block in range(4):
            focal, peer = history(block, 1, "independent")
            self.assertNotEqual(focal, peer)
            self.assertEqual((focal, focal), history(block, 1, "shared"))
            self.assertEqual((focal, peer), history(block, 1, "solo"))
            self.assertEqual((focal, peer), history(block, 1, "reset"))
            self.assertEqual((focal, peer), history(block, 1, "replay"))
            self.assertNotIn(focal, history(block, 2, "independent"))

    def test_message_firewall(self):
        e = Evidence(["focal trace"], ["peer trace"])
        self.assertNotIn("peer trace", e.context("reset"))
        self.assertNotIn("focal trace", e.context("independent"))
        self.assertIn("peer trace", e.context("solo"))
        self.assertIn("focal trace", e.context("solo"))
        self.assertEqual(e.context("replay"), e.context("independent"))
        with self.assertRaises(ValueError):
            validate("policy", "")
        with self.assertRaises(ValueError):
            validate("policy", "x" * 601)

    def test_freeze_precedes_sealed_evaluation(self):
        with tempfile.TemporaryDirectory() as d:
            with Ledger(
                Path(d) / "trial", {"run_id": "r", "model_version": "test"}
            ) as log:
                with self.assertRaises(RuntimeError):
                    log.seal(0)
                for arm in ARMS:
                    log.freeze(0, arm, "method")
                self.assertEqual(log.seal(0), {a: "method" for a in ARMS})
                with self.assertRaises(RuntimeError):
                    log.freeze(0, ARMS[0], "changed")
            rows = [
                json.loads(x)
                for x in (Path(d) / "trial" / "events.jsonl").read_text().splitlines()
            ]
            self.assertTrue(
                {
                    "run_id",
                    "condition",
                    "seed",
                    "model_version",
                    "episode",
                    "task_family",
                    "task_id",
                    "policy_version",
                    "input_tokens",
                    "output_tokens",
                    "tool_calls",
                    "cost",
                    "external_interactions",
                    "score",
                    "status",
                }
                <= rows[0].keys()
            )
            self.assertEqual(rows[0]["policy_version"], digest("method"))
            with self.assertRaises(FileExistsError):
                Ledger(Path(d) / "trial", {})

    def test_estimator_pairs_trajectories_and_rejects_incomplete_data(self):
        data = []
        for b in range(5):
            for arm in ARMS:
                data.append(
                    dict(
                        seed=b,
                        condition=arm,
                        pre=0.5,
                        post=0.75 if arm == "independent" else 0.5,
                    )
                )
        res = analyze(data)
        self.assertEqual(res["n"], 5)
        self.assertEqual(res["primary"]["mean"], 0.25)
        self.assertEqual(res["primary"]["sign_p"], 0.0625)
        for damaged in (data[:-1], data + data[:1]):
            with self.assertRaises(ValueError):
                analyze(damaged)


if __name__ == "__main__":
    unittest.main()


class PilotTests(unittest.TestCase):
    def test_schedule(self):
        from pilot import schedule

        for b in range(8):
            arms = schedule(b)
            self.assertEqual(set(arms), set(ARMS))
            self.assertLess(arms.index("independent"), arms.index("replay"))

    def test_no_promotion_on_ties(self):
        from pilot import select

        self.assertEqual(select("old", "new", 0.5, 0.5), "old")
        self.assertEqual(select("old", "new", 0.5, 0.51), "new")

    def test_reference_design_beats_random_on_development(self):
        from pilot import reference

        tasks = [generate("development", k) for k in range(50)]
        self.assertGreater(
            sum(
                reference(t, "balanced")["bits"] - reference(t, "random")["bits"]
                for t in tasks
            ),
            0,
        )

    def test_eval_reproducible_balanced_and_disjoint(self):
        from pilot import panel

        for b in range(4):
            ids = panel(b, 10)
            self.assertEqual(ids, panel(b, 10))
            self.assertEqual(len(set(ids)), 10)
            self.assertFalse(set(ids) & set(panel(b + 1, 10)))
            self.assertEqual(sum(i % 2 for i in ids), 5)
