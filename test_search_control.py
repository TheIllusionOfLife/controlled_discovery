import unittest
from collections import Counter
from itertools import product

from discovery import WEIGHTS, choose, held
from search_control import direction, masses, advance, expectation


class SearchControlTests(unittest.TestCase):
    def test_preserves_choices_for_all_weights(self):
        laws = held(552, 0).laws
        for weights in product(WEIGHTS, repeat=4):
            reduced = (0, 0, *direction(weights))
            for alive, available in ((laws, range(8)), (laws[:4], range(1, 8))):
                self.assertEqual(
                    choose(alive, available, weights), choose(alive, available, reduced)
                )
        self.assertNotEqual(direction((0, 0, 1, 2)), direction((0, 0, -1, -2)))

    def test_multiplicity_of_equivalent_rules(self):
        self.assertEqual(sum(masses().values()), 2401)
        self.assertEqual(len(masses()), 97)
        self.assertEqual(masses()[(0, 0)], 49)
        self.assertEqual(masses()[(1, 0)], 147)

    def test_distribution_matches_exhaustive_draws_including_ties(self):
        options = [0, 0, 1, 2]
        tasks = [{0: 1, 1: 1, 2: 2}, {0: 4, 1: 4, 2: 0}, {0: 2, 1: 3, 2: 2}]
        dist = Counter({1: 1})
        for k, scores in enumerate(tasks, 1):
            dist = advance(dist, Counter(options), scores)
            expected = Counter()
            for trial in product(options, repeat=k):
                winner = 1
                for round_scores, proposal in zip(tasks[:k], trial, strict=True):
                    if round_scores[proposal] > round_scores[winner]:
                        winner = proposal
                expected[winner] += 1
            self.assertEqual(dist, expected)
            self.assertEqual(sum(dist.values()), len(options) ** k)
        self.assertEqual(expectation(dist, {0: 1, 1: 0, 2: 0}), dist[0] / 64)
