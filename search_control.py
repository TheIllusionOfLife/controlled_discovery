"""Post-hoc integration over all unguided searches, conditional on each first rule."""

import json
from collections import Counter
from fractions import Fraction
from itertools import product
from math import gcd
from statistics import mean

from discovery import ROOT, WEIGHTS, WITHIN, accuracy, canonical, compare, panel
from growth import development
from longitudinal import ARMS, BLOCKS, STEPS, course


def direction(weights):
    # Within a menu c0+c2 and c1+c3 are fixed, so only differences matter.
    a, b, c, d = weights
    x, y = c - a, d - b
    scale = gcd(x, y) or 1
    return x // scale, y // scale


def masses():
    return Counter(map(direction, product(WEIGHTS, repeat=4)))


def advance(current, draws, scores):
    """Integer path counts preserve both multiplicity and the incumbent on ties."""
    result = Counter()
    for old, n in current.items():
        for new, m in draws.items():
            winner = new if scores[new] > scores[old] else old
            result[winner] += n * m
    return result


def expectation(counts, scores):
    return float(
        sum(n * Fraction(scores[k]) for k, n in counts.items()) / sum(counts.values())
    )


def integrate(block, history, draws):
    def scores(tasks):
        return {d: accuracy(tasks, (0, 0, *d)) for d in draws}

    def key(step, arm, field):
        return direction(canonical(block, history[step][arm][field]))

    distribution = Counter({key(0, "revised", "kept"): 1})
    path = [distribution]
    for family, cycle in course(block)[1:]:
        dev = scores(development(block, family, cycle))
        distribution = advance(distribution, draws, dev)
        path.append(distribution)
    test = scores(panel(block))
    final = {a: test[key(5, a, "kept")] for a in ARMS}
    diversity = {a: len({key(s, a, "proposal") for s in STEPS}) for a in ARMS}
    return dict(
        expected=[expectation(counts, test) for counts in path],
        final=final,
        distinct_proposals=diversity,
        reference=test[direction(WITHIN)],
    )


def analyze(data):
    draws = masses()
    rows = {b: integrate(b, data["trajectories"][str(b)], draws) for b in BLOCKS}
    for checkpoint in data["checkpoints"]:
        if checkpoint["step"] == 5:
            for arm, score in rows[checkpoint["block"]]["final"].items():
                if score != checkpoint[arm]["accuracy"]:
                    raise ValueError("direction reduction changed an observed score")
    expected = {b: r["expected"][-1] for b, r in rows.items()}
    return dict(
        directions=len(draws),
        paths=sum(draws.values()) ** (len(STEPS) - 1),
        expected_curve=[mean(r["expected"][s] for r in rows.values()) for s in STEPS],
        final_minus_expected={
            arm: compare({b: r["final"][arm] for b, r in rows.items()}, expected)
            for arm in ARMS
        },
        mean_distinct_proposals={
            arm: mean(r["distinct_proposals"][arm] for r in rows.values())
            for arm in ARMS
        },
        reference=mean(r["reference"] for r in rows.values()),
        blocks=rows,
    )


if __name__ == "__main__":
    source = ROOT / "evidence/longitudinal.json"
    print(json.dumps(analyze(json.loads(source.read_text())), indent=2))
