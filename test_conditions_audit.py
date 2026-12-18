import unittest

from conditions import run
from conditions_audit import audit, compare
from test_conditions import perfect


class ConditionAuditTests(unittest.TestCase):
    def test_invalid_never_stable_and_orders_are_paired(self):
        left = dict(truth="self", free=["self", None, "self"])
        right = dict(truth="learned", free=["learned", None, "self"])
        expected = dict(total=3, both=1, changed=1, stable=1, invalid=1)
        self.assertEqual(compare([(left, right)], "free"), expected)

    def test_factor_edges_and_perfect_behavior(self):
        result = run(perfect)
        report = audit(result)
        sizes = {
            "target": 20,
            "population": 20,
            "unused_target": 20,
            "unused_population": 20,
            "metric_switch": 30,
            "metric_decline": 10,
        }
        for key, n in sizes.items():
            for mode, count in (("free", 3), ("flat", 3), ("fields", 8)):
                stats = report["pairs"][key][mode]
                self.assertEqual(stats["total"], n * count)
                self.assertEqual(stats["both"], n * count)
                stable = key.startswith("unused") or key == "metric_decline"
                self.assertEqual(stats["stable"], n * count if stable else 0)
        self.assertEqual(report["extraction"]["target"]["correct"], 160)
        self.assertEqual(report["invalid"], 0)
        self.assertEqual(len(report["layouts"]), 5)
        self.assertEqual(report["styles"]["0"]["fields"], 1)
        result["rows"][0]["scores"]["fields"] = -1
        with self.assertRaisesRegex(ValueError, "score"):
            audit(result)

    def test_invalid_calls_counted_once_and_duplicate_detected(self):
        data = run(lambda k, b: ("", "length"))
        stats = audit(data)
        self.assertEqual(stats["invalid"], 1040)
        self.assertEqual(stats["pairs"]["metric_decline"]["fields"]["stable"], 0)
        data["rows"][-1] = data["rows"][0]
        with self.assertRaisesRegex(ValueError, "grid"):
            audit(data)

    def test_population_order_uses_only_relevant_tasks(self):
        data = run(perfect)
        row = next(r for r in data["rows"] if r["goal"] == "separate")
        row["extracted"]["population"] = [1, 0]
        row["fields"] = ["self", "counter"] * 4
        row["scores"]["fields"] = (
            row["scores"]["direct"] + row["scores"]["oracle"]
        ) / 2
        stats = audit(data)["population_by_order"]
        self.assertEqual(stats["separate"], [19, 20])
        self.assertEqual(stats["within"], [20, 20])
