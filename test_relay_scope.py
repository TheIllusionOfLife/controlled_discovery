import unittest
import relay_scope as r


class Scope(unittest.TestCase):
    def test_blind_filter(self):
        for k in range(3):
            self.assertEqual(r.render(k, "filter", True), r.render(k, "scope", True))
            self.assertEqual(r.render(k, "filter", False), "None")
            self.assertEqual(
                len(r.render(k, "neutral", True)), len(r.render(k, "scope", False))
            )

    def test_balanced(self):
        from collections import Counter

        rows = list(r.design())
        self.assertEqual(len(rows), 18)
        self.assertEqual(
            Counter(code[i] for i, code, alt in rows), Counter(A=6, B=6, C=6)
        )
        self.assertEqual(Counter(alt for i, code, alt in rows), Counter(A=6, B=6, C=6))
        self.assertTrue(all(code[i] != alt for i, code, alt in rows))
