import unittest
from unittest.mock import patch

from aggregate import CALIBRATION, Program, table, target_structure, training
from ambiguity import distinguish, survivors
from discovery import PROBES, practice, reward
from longitudinal import course


class AmbiguityTests(unittest.TestCase):
    def test_count_only_exact_fits_and_preserve_all_ties(self):
        rows = ((0, 0, 0, 0), (1, 1, 1, 1))
        a = Program(0, (), "sum", "x")
        b = Program(1, (), "sum", "x")
        c = Program(2, (), "sum", "y")
        counts, left = survivors([a, b, c], [(rows, 1), (rows, 1)])
        self.assertEqual(counts, [2, 2])
        self.assertEqual(left, [a, b])

    def test_first_disagreement_uses_unlabeled_inputs(self):
        b = CALIBRATION[0]
        good = Program(*target_structure(b), "max((y-x),x)")
        bad = Program(0, (), "sum", "0")
        self.assertIsNone(distinguish(b, [good, good]))
        with patch("ambiguity.reward", wraps=reward) as reveal:
            result = distinguish(b, [good, bad])
        self.assertEqual(reveal.call_count, 1)
        family, cycle = course(b)[0]
        laws = practice(b, family, 2 * cycle + 1).laws
        self.assertEqual(result["predictions"], [reward(laws, 0), 0])
        self.assertEqual(result["observed"], reward(laws, 0))
        self.assertEqual(result["probe"], 0)
        self.assertFalse(
            any(table(b, laws, k) in [m for m, _ in training(b)[0]] for k in PROBES)
        )
