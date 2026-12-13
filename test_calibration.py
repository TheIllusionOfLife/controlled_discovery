import unittest

from benchmark import split
from calibration import cases, score, summarize


class CalibrationTests(unittest.TestCase):
    def test_balanced_factorial(self):
        rows = cases()
        self.assertEqual(rows, cases())
        self.assertEqual(len(rows), 192)
        self.assertEqual(
            len({(x["block"], x["layout"], x["method"]) for x in rows}), 192
        )
        for layout in range(8):
            subset = [
                r for r in rows if r["layout"] == layout and r["method"] == "concrete"
            ]
            self.assertEqual(len(subset), 8)
            for r in subset:
                values = list(map(split, r["menu"].values()))
                self.assertEqual(values.count(1), 1)
                self.assertGreater(min(values), 0)
            self.assertEqual(sorted(r["best"] for r in subset), list("ABCDEFGH"))
            for field in ["display", "enum"]:
                self.assertEqual(
                    sorted(r[field].index(r["best"]) for r in subset), list(range(8))
                )

    def test_only_one_factor_changes(self):
        lookup = {
            x["layout"]: x
            for x in cases()
            if x["block"] == 0 and x["method"] == "abstract"
        }
        for i in range(8):
            for field, bit in [("labels", 1), ("display", 2), ("enum", 4)]:
                self.assertEqual(lookup[i][field] != lookup[0][field], bool(i & bit))
            self.assertEqual(list(lookup[i]["menu"]), list(lookup[i]["display"]))
            self.assertEqual(
                sorted(lookup[i]["menu"].values()), sorted(lookup[0]["menu"].values())
            )

    def test_fixed_label_fails_and_perfect_method_passes(self):
        rows = cases()
        records = [
            score(r, r["best"] if r["method"] == "concrete" else "A") for r in rows
        ]
        self.assertTrue(summarize(records)["passed"])
        fixed = [score(r, "A") for r in rows]
        result = summarize(fixed)
        self.assertFalse(result["passed"])
        self.assertEqual(result["methods"]["concrete"]["hit_rate"], 0.125)
        for invalid in [records[:-1], records + [records[0]]]:
            with self.assertRaises(ValueError):
                summarize(invalid)
        with self.assertRaises(ValueError):
            score(rows[0], "none")
