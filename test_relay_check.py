import unittest
import relay_check as c


class Checks(unittest.TestCase):
    def test_design(self):
        for i in range(12):
            truth, claims, blind, code = c.block(i)
            self.assertEqual({x == truth for x in claims}, {True, False})
            self.assertIn(blind, range(3))
            self.assertEqual(sorted(code), list("ABC"))

    def test_outcome(self):
        self.assertEqual(c.feedback(0, 0), "Check of span: reliable.")
        self.assertEqual(c.feedback(1, 0), "Check of gain: noise.")

    def test_information(self):
        for claim in range(3):
            for probe in range(3):
                self.assertEqual(c.ceiling(claim, probe), 0.75)
