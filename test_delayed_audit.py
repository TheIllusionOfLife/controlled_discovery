import unittest
from itertools import product
from unittest.mock import Mock

import active
import delayed


class DelayedAuditTests(unittest.TestCase):
    def test_first_bad_reading_and_alternative_update(self):
        import delayed_audit as audit

        grid = [[0] * 3, [1] * 3]
        tree = delayed.build(grid, lambda g, o, m: len(o))
        scores = [1, 0]
        truth = [0] * 3
        self.assertEqual(audit.follow(tree, grid, truth, scores, (1, 0, 0), False), 1)
        self.assertEqual(audit.follow(tree, grid, truth, scores, (1, 0, 0), True), 0)
        self.assertEqual(audit.follow(tree, grid, truth, scores, (1, 1, 0), False), 0)
        for errors in product((0, 1), repeat=3):
            self.assertEqual(
                audit.follow(tree, grid, truth, scores, errors, False),
                int(sum(errors) < 2),
            )

    def test_check_target_and_reject_incorrect_scores(self):
        import delayed_audit as audit

        b = next(iter(delayed.PAIRS))
        log = Mock()
        log.ask.side_effect = lambda key, seed, prompt, programs: programs[0]
        record = delayed.train(log, b)
        record["choices"] = dict(memory="A", rotated="B", blind="C")
        delayed.score(b, record)
        for op in active.OPS:
            result = audit.check(b, record, op)
            self.assertAlmostEqual(result["five"], record["laws"][op]["noisy"]["five"])
            self.assertGreaterEqual(result["full"], result["short"])
        record["laws"]["^"]["noisy"]["hard"] += 0.01
        with self.assertRaises(ValueError):
            audit.check(b, record, "^")
