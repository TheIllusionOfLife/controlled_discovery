import unittest
import relay_generations as g


class Generations(unittest.TestCase):
    def test_constraints(self):
        self.assertEqual(g.remaining([(0, False), (1, False)]), [2])
        self.assertEqual(g.remaining([(2, True)]), [2])
        self.assertEqual(g.remaining([(1, False)]), [0, 2])
        with self.assertRaises(ValueError):
            g.remaining([(1, False), (1, True)])

    def test_boundary(self):
        evidence = [(1, False), (0, False)]
        self.assertIn("delay", g.archive("checked", evidence, 0))
        self.assertNotIn("span", g.archive("checked", evidence, 0))
        self.assertIn("span", g.archive("claim", evidence, 0))
        self.assertNotIn("gain", g.archive("claim", evidence, 0))
        self.assertNotIn("delay", g.archive("raw", evidence, 0))
        self.assertEqual(g.archive("reset", evidence, 0), g.archive("raw", [], None))

    def test_full_factorial(self):
        for t, seq in g.worlds():
            self.assertEqual(g.remaining([(p, p == t) for p in seq[:2]]), [t])
