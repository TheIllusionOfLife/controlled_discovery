import unittest
import relay_sender as r


class Sender(unittest.TestCase):
    def test_rows(self):
        rows = [
            dict(rule=3, sender=0, copy=1, review=0),
            dict(rule=1, sender=0, copy=0, review=1),
            dict(rule=5, sender=None, copy=2, review=None),
        ]
        stats = r.summarize(rows)
        self.assertEqual(stats["copy"]["inherited_wrong"], 1)
        self.assertEqual(stats["copy"]["repairs"], 1)
        self.assertEqual(stats["copy"]["losses"], 1)
        self.assertEqual(stats["review"]["hits"], 2)

    def test_message(self):
        self.assertEqual(r.claim(None), "No field transmitted.")
        self.assertEqual(r.claim(1), "Proposed field: gain.")
        self.assertNotIn("sensor", r.claim(2))
