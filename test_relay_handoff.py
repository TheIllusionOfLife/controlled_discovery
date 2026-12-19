import unittest
import relay_handoff as h
from relay import FIELDS


class Handoff(unittest.TestCase):
    def test_disconnected(self):
        cases = h.cases()
        self.assertEqual(len(cases), 36)
        for r in cases:
            records = h.artifacts(r)
            self.assertEqual(records["verified"], "Field: " + FIELDS[r["truth"]])
            self.assertEqual(records["bare"], "None")
            msg, truth = h.trial(r, "bare", False)
            msg2, other = h.trial(r, "bare", True)
            self.assertNotEqual(other, truth)
            self.assertNotIn("certificate", msg)
            self.assertIn("certificate", msg2)

    def test_reader_field(self):
        r = h.cases()[0]
        self.assertEqual(h.artifacts(r)["reader"], "Field: " + FIELDS[r["choice"]])
