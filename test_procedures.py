import unittest

from procedures import (
    ARMS,
    packets,
    compile_rule,
    transfer_task,
    evaluate,
    summarize,
    prompts,
)


class ProcedureTests(unittest.TestCase):
    def test_restricted_arithmetic_and_no_name_lookup(self):
        self.assertEqual(compile_rule("x*y")(2, 5), 10)
        self.assertEqual(compile_rule("-abs(x-y)")(1, 5), -4)
        self.assertEqual(compile_rule("max(x,y)-min(x,y)")(2, 6), 4)
        for text in (
            "x**1000",
            "x/y",
            "abs(x,y)",
            "open('file')",
            "x.__class__",
            "foo",
            "999999999999",
            "True",
            "x+",
            "x+" * 40 + "y",
        ):
            with self.subTest(text=text), self.assertRaises(ValueError):
                compile_rule(text)

    def test_opposite_support_and_matched_histories(self):
        for b in range(10):
            left, right = packets(b)
            self.assertEqual(len(left), len(right))
            self.assertEqual(
                sorted(u for x, y, u in left), sorted(u for x, y, u in right)
            )
            self.assertTrue(all((x - y) * (-1) ** b <= 0 for x, y, u in left))
            self.assertTrue(all((x - y) * (-1) ** b >= 0 for x, y, u in right))
            for x, y, u in left + right:
                self.assertLess(x + y, 8)
                self.assertAlmostEqual(u, 2 * x * y / (x + y), places=3)
            a = prompts(b, "shared")
            c = prompts(b, "independent")
            self.assertEqual(a[1], c[1])
            self.assertNotEqual(a[0], c[0])
            self.assertNotIn("reward=", str(prompts(b, "blind")))
            self.assertIn("reward=", str(prompts(b, "solo")))

    def test_fresh_structures_and_transfer(self):
        tasks = [transfer_task(i) for i in range(80)]
        self.assertEqual(len({t.family for t in tasks}), 2)
        self.assertFalse(
            {t.family for t in tasks} & {"threshold", "interval", "parity", "circuit"}
        )
        for i, t in enumerate(tasks):
            self.assertEqual(t, transfer_task(i))
            self.assertEqual(len({law[8:] for law in t.laws}), 8)
            self.assertEqual(len({law[:8] for law in t.laws}), 8)
        self.assertGreater(evaluate("x*y", tasks)["bits"], evaluate("0", tasks)["bits"])
        self.assertEqual(evaluate("x*y", tasks), evaluate("-abs(x-y)", tasks))
        self.assertEqual(
            evaluate("illegal", tasks)["score"], evaluate("0", tasks)["score"]
        )
        self.assertFalse(evaluate("illegal", tasks)["valid"])

    def test_pairing_and_duplicate_rejection(self):
        data = [
            dict(block=b, arm=a, bits=1 + (a == "solo"), score=0.5, valid=True)
            for b in range(4)
            for a in ARMS
        ]
        self.assertEqual(summarize(data)["solo_minus_blind"]["bits"]["mean"], 1)
        for rows in (data[:-1], data + data[:1]):
            with self.assertRaises(ValueError):
                summarize(rows)
