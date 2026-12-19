import io
import unittest
import relay as r


class Calibration(unittest.TestCase):
    def test_rank_and_value(self):
        table = [[1, 3, 2], [2, 1, 3], [3, 2, 1]]
        self.assertEqual([r.best(table, k) for k in range(6)], list("CABABC"))
        self.assertEqual(r.utility("B", "B"), 1)
        self.assertEqual(r.utility("A", "B"), 0.5)
        self.assertEqual(r.utility(None, "B"), 0.5)

    def test_cases(self):
        cases = list(r.calibration())
        self.assertEqual(len(cases), 18)
        for k in range(6):
            self.assertEqual({r.best(t, i) for i, t in cases if i == k}, set("ABC"))

    def test_parse(self):
        self.assertEqual(r.decode('"B"', "stop", "json"), "B")
        self.assertEqual(r.decode(" B\n", "stop", "text"), "B")
        for s in ["B or C", "AB", ""]:
            self.assertIsNone(r.decode(s, "stop", "text"))
        self.assertIsNone(r.decode("A", "length", "text"))

    def test_mismatch(self):
        with self.assertRaises(ValueError):
            r.Session(io.StringIO('{"key":"bad"}\n')).query("e4b", "q", "hello", "text")
