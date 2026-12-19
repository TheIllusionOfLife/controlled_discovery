import unittest
import relay_team as t


class Team(unittest.TestCase):
    def test_design(self):
        for first, code in t.design():
            self.assertEqual(len(code), 3)
            for truth in range(3):
                if truth == first:
                    continue
                self.assertEqual(
                    t.survivors(first, first, truth),
                    [i for i in range(3) if i != first],
                )
                self.assertEqual(
                    t.survivors(first, None, truth), t.survivors(first, first, truth)
                )
                for second in range(3):
                    if first != second:
                        self.assertEqual(t.survivors(first, second, truth), [truth])

    def test_replay(self):
        self.assertEqual(t.schedule([0, 1, 2], 0), dict(live=0, replay=1, fixed=1))
        self.assertEqual(t.schedule([0, 1, 2], 2), dict(live=2, replay=0, fixed=0))
