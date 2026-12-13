import unittest
from diagnostic import cases, aggregate
from benchmark import split
from collections import Counter


class DiagnosticTests(unittest.TestCase):
    def test_orthogonal_equal_menu_sets(self):
        data = list(cases())
        self.assertEqual(len(data), 64)
        self.assertEqual(
            Counter((x["method"], x["best"], x["reverse"]) for x in data).most_common()[
                0
            ][1],
            8,
        )
        for x in data:
            self.assertEqual(
                max(x["menu"], key=lambda a: split(x["menu"][a])), x["best"]
            )
            self.assertEqual(split(x["menu"][x["best"]]), 1)
            self.assertEqual(sum(split(v) for v in x["menu"].values()), 1)
        self.assertEqual(len({tuple(x["menu"].items()) for x in data}), 16)

    def test_position_only_is_chance(self):
        data = [dict(x, choice="A") for x in cases()]
        for s in aggregate(data).values():
            self.assertEqual(s["accuracy"], 0.5)
            self.assertEqual(s["a_rate"], 1)
            self.assertEqual(s["both_correct"], 0)
        with self.assertRaises(ValueError):
            aggregate(data[:-1])
