import unittest
import relay_ranks as r
from relay import best, RULES


class Ranks(unittest.TestCase):
    def test_all_named(self):
        t = [[7, 3, 2], [3, 1, 7], [1, 2, 8]]
        self.assertEqual(
            r.ranks(t, 0), "highest span = A\nhighest gain = A\nhighest delay = C"
        )
        self.assertIn("lowest delay = A", r.ranks(t, 3))

    def test_blind_matched(self):
        for k in range(6):
            tables = r.panels("dev", k)
            self.assertEqual({best(t, k) for t in tables}, set("ABC"))
            for t in tables:
                self.assertEqual(len({best(t, i) for i in r.pool(k)}), 3)
                self.assertEqual(len({r.prompt(t, i, "unknown") for i in r.pool(k)}), 1)
                self.assertIn(RULES[k], r.prompt(t, k, RULES[k]))
