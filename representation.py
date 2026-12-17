"""Fit additive nonlinear features to local outcomes, then transfer to whole tasks."""

from functools import lru_cache
from itertools import combinations, product
from random import Random
from statistics import mean

from discovery import (
    FAMILIES,
    PROBES,
    accuracy,
    canonical,
    cells,
    compare,
    examples,
    groups,
    held,
    panel,
    reward,
    run,
)
from experience import fit as rank
from growth import passes
from longitudinal import course
from pilot import seed_for
from procedures import compile_rule

CALIBRATION = range(1704, 1728)
BLOCKS = range(1728, 1776)
MODEL_ARMS = ("real", "blind", "scrambled")
ARMS = (*MODEL_ARMS, "symbolic", "partial", "rotated", "first", "linear")


def encode(b, zeros, total):
    return (total, zeros) if b % 2 else (zeros, total)


def packet(b, shift=False):
    rows = []
    rng = Random(f"local/{b}")
    for n in range(1, 6):
        rewards = []
        for zeros in range(n + 1):
            bits = "0" * zeros + "1" * (n - zeros)
            prediction = "1" if bits.count("1") > bits.count("0") else "0"
            rewards.append(bits.count(prediction))
        for x in range(n + 1):
            rows.append((*encode(b, x, n), rewards[(x + int(shift)) % (n + 1)]))
    rng.shuffle(rows)
    return rows


def prompt(b, arm):
    data = "\n".join(
        f"x={x} y={y}" + ("" if arm == "blind" else f" reward={v}")
        for x, y, v in packet(b, arm == "scrambled")
    )
    return (
        "Infer a formula for local reward from two integer readings x and y. "
        "A calculator adds your formula across many readings for each experiment and chooses the largest total. "
        "Future readings can be larger. Return only one arithmetic expression of at most 100 characters. "
        "Use x, y, single-digit integers, +, -, *, parentheses, abs with one argument, min or max with two arguments. "
        "No prose, assignment or markdown.\n" + data
    )


@lru_cache(maxsize=1)
def library():
    leaves = ("x", "y", "0", "1")

    def combine(a, b):
        return (
            f"({a}+{b})",
            f"({a}-{b})",
            f"({a}*{b})",
            f"min({a},{b})",
            f"max({a},{b})",
        )

    small = [f"abs({x})" for x in leaves]
    for a, b in product(leaves, repeat=2):
        small.extend(combine(a, b))
    pool = [*leaves, *small]
    for a in small:
        pool.append(f"abs({a})")
        for b in leaves:
            pool.extend(combine(a, b))
            pool.extend(combine(b, a))
    return tuple(sorted(set(pool), key=lambda s: (len(s), s)))


@lru_cache(maxsize=1)
def compiled():
    return [(s, compile_rule(s)) for s in library()]


def fit(rows):
    def loss(item):
        return sum(abs(item[1](x, y) - v) for x, y, v in rows)

    return min(compiled(), key=loss)[0]


def score(b, laws, k, rule):
    total = 0
    for group in groups(laws, k):
        for j in range(8, 16):
            zeros = sum(r[j] == "0" for r in group)
            total += rule(*encode(b, zeros, len(group)))
    return total


def transfer(b, laws, rule):
    def choose(group, available):
        return max(available, key=lambda i: score(b, group, i, rule))

    first = choose(laws, PROBES)
    remaining = tuple(i for i in PROBES if i != first)
    return sum(reward(g, choose(g, remaining)) for g in groups(laws, first) if g) / 64


def collision(b):
    for t in range(256):
        laws = held(b, 1000 + t).laws
        features = [cells(laws, i) for i in PROBES]
        for i, j in combinations(PROBES, 2):
            if features[i] == features[j] and reward(laws, i) != reward(laws, j):
                return laws, i, j
    raise ValueError("no distinguishing pair")


def evaluate(b, expr, tasks, pair):
    valid = True
    try:
        rule = compile_rule(expr)
    except ValueError:
        rule = compile_rule("0")
        valid = False
    exact = all(
        rule(*encode(b, x, n)) == max(x, n - x)
        for n in (0, 6, 7, 8)
        for x in range(n + 1)
    )
    laws, i, j = pair
    separates = (score(b, laws, i, rule) - score(b, laws, j, rule)) * (
        reward(laws, i) - reward(laws, j)
    ) > 0
    scores = {
        f: mean(transfer(b, t.laws, rule) for t in tasks if t.family == f)
        for f in FAMILIES
    }
    return dict(
        expression=expr,
        valid=valid,
        exact=exact,
        separates=separates,
        accuracy=mean(scores.values()),
        **scores,
    )


def freeze(log, b):
    proposals = {}
    for arm in Random(f"formulas/{b}").sample(MODEL_ARMS, len(MODEL_ARMS)):
        proposals[arm] = log.ask(
            f"{b}/{arm}", seed_for("formula", b), prompt(b, arm), note=True
        )
    return proposals


def controls(b):
    rows = [r for family, cycle in course(b) for r in examples(b, family, cycle)]
    return dict(
        symbolic=fit(packet(b)),
        partial=fit(packet(b)[:3]),
        rotated=fit(packet(b, True)),
        first="0",
        linear=canonical(b, rank(b, rows)),
    )


def assess(b, proposals):
    tasks = panel(b)
    pair = collision(b)
    data = {}
    for arm, expr in proposals.items():
        if arm == "linear":
            values = {
                f: accuracy([t for t in tasks if t.family == f], expr) for f in FAMILIES
            }
            data[arm] = dict(weights=expr, accuracy=mean(values.values()), **values)
        else:
            data[arm] = evaluate(b, expr, tasks, pair)
    return dict(block=b, pair=pair, results=data)


def calibration():
    rows = [assess(b, controls(b)) for b in CALIBRATION]
    means = {
        a: mean(r["results"][a]["accuracy"] for r in rows)
        for a in ("symbolic", "partial", "rotated", "first", "linear")
    }
    return dict(means=means, rows=rows)


def summarize(rows):
    if [r["block"] for r in rows] != list(BLOCKS):
        raise ValueError("missing or duplicate block")
    stats = {}
    scores = {}
    for a in ARMS:
        values = {r["block"]: r["results"][a] for r in rows}
        scores[a] = {b: v["accuracy"] for b, v in values.items()}
        stats[a] = {
            k: mean(v[k] for v in values.values()) for k in ("accuracy", *FAMILIES)
        }
        if a != "linear":
            stats[a].update(
                {
                    k: sum(v[k] for v in values.values())
                    for k in ("valid", "exact", "separates")
                }
            )
    effects = {a: compare(scores["real"], scores[a]) for a in ARMS[1:]}
    supported = (
        all(
            passes(effects[a]) and all(stats["real"][f] > stats[a][f] for f in FAMILIES)
            for a in ("blind", "scrambled")
        )
        and stats["real"]["separates"] >= 24
    )
    symbolic = {
        a: compare(scores["symbolic"], scores[a])
        for a in ("partial", "rotated", "linear")
    }
    return dict(stats=stats, effects=effects, symbolic=symbolic, supported=supported)


def study(log):
    frozen = {b: freeze(log, b) | controls(b) for b in BLOCKS}
    rows = [assess(b, proposals) for b, proposals in frozen.items()]
    return dict(summary=summarize(rows), rows=rows)


if __name__ == "__main__":
    run(study)
