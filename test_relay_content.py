import unittest
import relay_content as c
from relay import FIELDS


class Content(unittest.TestCase):
    def test_consistent_records(self):
        for b in range(18):
            k, code, arms = c.records(b)
            self.assertEqual(set(arms), {"private", "success", "refuted", "method"})
            self.assertIn(FIELDS[k % 3], arms["success"])
            self.assertNotIn(FIELDS[k % 3], arms["refuted"])
            self.assertEqual(c.field(code, code[k % 3]), k % 3)
            self.assertIsNone(c.field(code, None))

    def test_reversal(self):
        for k in range(6):
            self.assertEqual(c.deploy(0, k, k % 3), [1, 1])
            self.assertEqual(c.deploy(0, k, None), [0.5, 0.5])
            self.assertEqual(c.deploy(0, k, (k + 1) % 3), [0.5, 0.5])

    def test_contrast(self):
        self.assertEqual(c.contrast([0.5] * 4, [1] * 4), [-0.5] * 3)
