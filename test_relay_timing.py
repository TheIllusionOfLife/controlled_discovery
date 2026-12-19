import unittest
import relay_timing as t


class Timing(unittest.TestCase):
    def test_equal_exposure(self):
        events = [(1, False), (1, False)]
        for arm in ("early", "spread"):
            packets = t.allocate(arm, events)
            self.assertEqual([p for batch in packets for p in batch], events)
        self.assertEqual(t.allocate("independent", events), [[], []])

    def test_ceiling_and_duplicates(self):
        self.assertEqual(t.measure(2, [0, 0], [0, 0]), (0.75, 3, 3))
        self.assertEqual(t.measure(2, [0, 0], [1, 1]), (1, 2, 2))
        self.assertEqual(t.measure(2, [0, 0], [2, None]), (1, 1, 1))
        self.assertEqual(t.measure(0, [0, 0], [0, 0]), (1, 3, 0))

    def test_grid(self):
        self.assertEqual(len(list(t.design())), 972)
        self.assertEqual(sum(t.ambiguous(x, y, z) for x, y, z, _, _ in t.design()), 216)
