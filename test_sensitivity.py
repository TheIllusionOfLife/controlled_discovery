import unittest
from dataclasses import replace

from procedures import transfer_task, evaluate
from sensitivity import exact, upper_bound


class SensitivityTests(unittest.TestCase):
    def test_marginalization(self):
        task = transfer_task(17)
        panel = [replace(task, answer=i) for i in range(8)]
        for expr in ("0", "x*y", "abs(x-y)", "bad rule"):
            result = exact(task, expr)
            self.assertEqual(result, evaluate(expr, panel)["score"])
            self.assertEqual(result, exact(panel[0], expr))
            self.assertLessEqual(result, upper_bound(task))

    def test_known_bound_for_orthogonal_targets(self):
        from benchmark import Task

        laws = tuple(f"{i:03b}" + "0" * 5 + str(i % 2) * 8 for i in range(8))
        task = Task("orthogonal", laws, 0)
        self.assertEqual(exact(task, "0"), 0.5)
        self.assertEqual(exact(task, "x*y"), 0.5)
        self.assertEqual(upper_bound(task), 1)
