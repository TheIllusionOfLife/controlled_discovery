"""Exact development screen for transferring a choice between two instruments."""

import json
from collections import defaultdict
from fractions import Fraction as F
from itertools import product
from math import comb
from statistics import mean

INPUTS = tuple(product((0, 1), repeat=3))
SOURCE = tuple(zip(*((x, y, x & y, x | y, x ^ y) for x, y, z in INPUTS), strict=True))
TARGET = tuple(
    zip(*((x, y, z, x ^ y ^ z, int(x + y + z >= 2)) for x, y, z in INPUTS), strict=True)
)
HISTORIES = (1, 2, 4, 8, 16)
REFERENCE = 2


def correct(rule, prediction):
    return sum(x == y for x, y in zip(rule, prediction, strict=True))


def optimize(table, rates, depth):
    """Sum unnormalized rewards over hidden states, maximizing at each node."""
    n = len(table[0])
    if not 1 <= depth <= n:
        raise ValueError("invalid depth")
    states = [(row, p) for row in table for p in rates]
    rewards = [[correct(row, prediction) for row, p in states] for prediction in table]

    def solve(remaining, weights, steps):
        if not steps:
            values = [
                sum(w * r for w, r in zip(weights, rs, strict=True)) for rs in rewards
            ]
            return values.index(max(values)), max(values)
        best = -1
        for i in remaining:
            rest = tuple(j for j in remaining if j != i)
            children = []
            value = 0
            for bit in (0, 1):
                updated = [
                    w * (100 - p if row[i] == bit else p)
                    for w, (row, p) in zip(weights, states, strict=True)
                ]
                child, score = solve(rest, updated, steps - 1)
                children.append(child)
                value += score
            if value > best:
                tree, best = (i, *children), value
        return tree, best

    tree, value = solve(range(n), [1] * len(states), depth)
    return tree, F(value, len(states) * n * 100**depth)


def distributions(table, tree, rate):
    """Forward evaluation by law. Return distributions of held scores in counts."""
    rows = []
    for rule in table:
        dist = defaultdict(F)

        def visit(node, used, probability):
            if isinstance(node, int):
                dist[correct(rule, table[node])] += probability
                return
            i, left, right = node
            if i in used or not 0 <= i < len(rule):
                raise ValueError("invalid measurement")
            for bit, child in enumerate((left, right)):
                likelihood = F(100 - rate if rule[i] == bit else rate, 100)
                visit(child, used | {i}, probability * likelihood)

        visit(tree, set(), F(1))
        rows.append(dict(sorted(dist.items())))
    return tuple(rows)


def accuracy(rows, *, width):
    return mean(sum(k * p for k, p in row.items()) for row in rows) / width


def paired_gaps(rapid, reference):
    """Mix after taking the difference on the same hidden device."""
    gaps = defaultdict(F)
    for fast, slow in zip(rapid, reference, strict=True):
        for a, p in fast.items():
            for b, q in slow.items():
                gaps[a - b] += p * q / len(rapid)
    return dict(sorted(gaps.items()))


def selection(gaps, milestones):
    total = {0: F(1)}
    result = {}
    for n in range(1, max(milestones) + 1):
        updated = defaultdict(F)
        for i, p in total.items():
            for j, q in gaps.items():
                updated[i + j] += p * q
        total = updated
        if n in milestones:
            result[n] = (
                sum(p for k, p in total.items() if k > 0) + total.get(0, F(0)) / 2
            )
    return result


def transfer(target, choices):
    def apply(probs):
        return mean(
            p * fast + (1 - p) * slow
            for (fast, slow), p in zip(target, probs, strict=True)
        )

    related = apply(choices)
    reversed_score = apply(choices[::-1])
    return dict(
        related=related,
        unrelated=apply([mean(choices)] * 2),
        reversed=reversed_score,
        switch_25=(3 * related + reversed_score) / 4,
    )


def plan(table, rates):
    rapid, fast_value = optimize(table, rates, 3)
    reference, slow_value = optimize(table, (REFERENCE,), 1)
    slow = distributions(table, reference, REFERENCE)
    fast = [distributions(table, rapid, p) for p in rates]
    fast_scores = [accuracy(f, width=len(table[0])) for f in fast]
    if (
        mean(fast_scores) != fast_value
        or accuracy(slow, width=len(table[0])) != slow_value
    ):
        raise ValueError("planning and forward replay disagree")
    return dict(
        rapid_tree=rapid,
        reference_tree=reference,
        scores=[(score, slow_value) for score in fast_scores],
        gaps=[paired_gaps(f, slow) for f in fast],
    )


def screen(rates):
    source, target = (plan(table, rates) for table in (SOURCE, TARGET))
    scores = target["scores"]
    blind = max(map(mean, zip(*scores, strict=True)))
    ceiling = mean(map(max, scores))
    selections = [selection(dist, HISTORIES) for dist in source["gaps"]]
    curve = {}
    for n in HISTORIES:
        choices = tuple(s[n] for s in selections)
        result = transfer(scores, choices)
        curve[n] = dict(
            rapid_probability=choices,
            **result,
            over_blind=result["related"] - blind,
            over_unrelated=result["related"] - result["unrelated"],
        )
    checks = dict(
        crossover=(scores[0][0] - scores[0][1]) * (scores[1][0] - scores[1][1]) < 0,
        room=ceiling - blind >= F(4, 100),
        blind=curve[8]["over_blind"] >= F(2, 100),
        unrelated=curve[8]["over_unrelated"] >= F(2, 100),
        accumulation=curve[8]["related"] > curve[1]["related"],
    )
    return dict(
        rates=rates,
        source=source,
        target=target,
        blind=blind,
        ceiling=ceiling,
        curve=curve,
        checks=checks,
        passed=all(checks.values()),
    )


def calibration(rates, target, reads):
    """Best choice between frozen trees after rapid readings with known answers."""
    value = F(0)
    for errors in range(reads + 1):
        counts = [
            comb(reads, errors) * p**errors * (100 - p) ** (reads - errors)
            for p in rates
        ]
        value += max(
            sum(n * v for n, v in zip(counts, scores, strict=True))
            for scores in zip(*target, strict=True)
        )
    return value / (len(rates) * 100**reads)


def switch_limit(related, reversed_score, threshold):
    if not reversed_score < threshold <= related:
        return None
    return (related - threshold) / (related - reversed_score)


def diagnostics(case):
    row = case["curve"][8]

    def limit(threshold):
        return switch_limit(row["related"], row["reversed"], threshold)

    return dict(
        calibration={
            n: calibration(case["rates"], case["target"]["scores"], n)
            for n in range(49)
        },
        switch_break_even=limit(case["blind"]),
        switch_limit_two_points=limit(case["blind"] + F(2, 100)),
    )


def study():
    cases = [screen(pair) for pair in [(5, 40), (10, 35), (15, 30), (20, 20)]]
    null = all(not row["over_unrelated"] for row in cases[-1]["curve"].values())
    return dict(
        cases=cases,
        null=null,
        advance=cases[0]["passed"] and null,
        diagnostics=diagnostics(cases[0]),
    )


if __name__ == "__main__":
    print(json.dumps(study(), default=float, indent=2))
