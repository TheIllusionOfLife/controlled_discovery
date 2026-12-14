"""Induce a grouping, local expression and reduction from whole-probe rewards."""

import argparse
import json
from array import array
from collections import Counter
from functools import lru_cache
from itertools import combinations, product
from random import Random
from statistics import mean
from typing import NamedTuple

from benchmark import Task
from discovery import PROBES, cells, compare, groups, held, layout, practice, reward
from growth import passes
from longitudinal import course
from procedures import compile_rule
from representation import compiled

CALIBRATION = range(1800, 1824)
BLOCKS = range(1824, 1872)
FAMILIES = ("one_of_three", "inner_product")
ARMS = ("learned", "random", "scrambled", "restricted", "fixed", "early", "broad")
REDUCE = {"sum": sum, "min": min, "max": max}


class Program(NamedTuple):
    field: int
    keys: tuple
    fold: str
    formula: str


def table(b, laws, k):
    """A multiset of observations. Each field has a stable anonymous slot."""
    order = layout(b)
    rows = []
    for i, law in enumerate(laws):
        for j, bit in enumerate(law[8:]):
            record = (i, j, int(law[k]), int(bit))
            rows.append(tuple(record[c] for c in order))
    return tuple(sorted(rows))


def target_structure(b):
    # Only the privileged comparator and the evaluator use these roles.
    order = layout(b)
    return order.index(3), tuple(sorted((order.index(1), order.index(2)))), "sum"


def partition(rows, field, keys):
    buckets = {}
    for row in rows:
        key = tuple(row[i] for i in keys)
        counts = buckets.setdefault(key, [0, 0])
        counts[0] += row[field] == 0
        counts[1] += 1
    return tuple(sorted(map(tuple, buckets.values())))


@lru_cache(maxsize=1)
def formulas():
    # Collapse equivalent syntax across the full possible count domain.
    unique = {}
    for expr, fn in compiled():
        values = array("i", (fn(x, n) for n in range(65) for x in range(n + 1)))
        unique.setdefault(values.tobytes(), expr)
    return tuple(unique.values())


@lru_cache(maxsize=1)
def space():
    programs = []
    for field in range(4):
        others = [k for k in range(4) if k != field]
        for n in range(4):
            for keys in combinations(others, n):
                for fold, expr in product(REDUCE, formulas()):
                    programs.append(Program(field, keys, fold, expr))
    return tuple(programs)


@lru_cache(maxsize=4096)
def function(expr):
    return compile_rule(expr)


def predict(rows, p):
    f = function(p.formula)
    return REDUCE[p.fold](f(x, y) for x, y in partition(rows, p.field, p.keys))


def training(b):
    real = []
    sham = []
    for f, cycle in course(b)[:4]:
        laws = practice(b, f, 2 * cycle).laws
        menu = [(table(b, laws, k), reward(laws, k)) for k in PROBES]
        real.extend(menu)
        sham.extend((rows, menu[(k + 1) % 8][1]) for k, (rows, _) in enumerate(menu))
    return real, sham


@lru_cache(maxsize=100000)
def reductions(counts, expr):
    f = function(expr)
    values = [f(x, y) for x, y in counts]
    return {"sum": sum(values), "max": max(values), "min": min(values)}


def search(b, data, *, controls=True):
    if len(data) != 32:
        raise ValueError("expected four practice menus")

    # Cache partitions independently of labels. Count every requested prediction
    # even when some equivalent operations were already computed for another arm.
    @lru_cache(maxsize=None)
    def counts(i, field, keys):
        return partition(data[i][0], field, keys)

    def loss(p, start, end):
        field, keys, fold, expr = p
        return sum(
            abs(reductions(counts(i, field, keys), expr)[fold] - data[i][1])
            for i in range(start, end)
        )

    order = list(space())
    Random(f"pool/{b}").shuffle(order)
    candidates = order
    totals = Counter()
    used = cost = 0
    sizes = []
    trajectory = []
    for stop in (2, 4, 8, 16, 32):
        sizes.append(len(candidates))
        for p in candidates:
            totals[p] += loss(p, used, stop)
            cost += stop - used
        used = stop
        candidates = sorted(candidates, key=totals.get)
        trajectory.append(
            dict(rows=stop, program=candidates[0], error=totals[candidates[0]])
        )
        candidates = candidates[: len(candidates) // 2]
    winner = trajectory[-1]["program"]
    out = dict(
        learned=winner,
        loss=totals[winner],
        early=trajectory[0]["program"],
        cost=cost,
        survivors=sizes,
        trajectory=trajectory,
    )
    if controls:
        n, rem = divmod(cost, len(data))
        if rem:
            raise ValueError("unequal budgets")

        def fit(options):
            return min(options, key=lambda p: loss(p, 0, len(data)))

        fixed = target_structure(b)
        out.update(
            random=fit(order[:n]),
            random_cost=n * len(data),
            broad=min(order, key=lambda p: loss(p, 0, 6)),
            broad_cost=len(order) * 6,
            restricted=fit(p for p in order if len(p.keys) <= 1),
            fixed=fit(p for p in order if p[:3] == fixed),
        )
    return out


def trial(b):
    real, sham = training(b)
    learned = search(b, real)
    other = search(b, sham, controls=False)
    return dict(
        block=b,
        layout=layout(b),
        rewards=[v for _, v in real],
        scrambled=other["learned"],
        scrambled_trajectory=other["trajectory"],
        **learned,
    )


def unseen(b, i):
    rng = Random(f"aggregate/{b}/{i}")
    family = FAMILIES[i % 2]
    inputs = rng.sample(range(16), 16)
    rows = []
    for _ in range(1024):
        if family == "one_of_three":
            mask = rng.randrange(16)
            selected = 15 ^ (1 << rng.randrange(4))
            row = "".join(
                str(int(((v ^ mask) & selected).bit_count() == 1)) for v in inputs
            )
        else:
            mask = rng.randrange(16)
            a, c, d, e = rng.sample((1, 2, 4, 8), 4)
            row = "".join(
                str(int(bool(v & a and v & c) ^ bool(v & d and v & e)))
                for v in (x ^ mask for x in inputs)
            )
        if rng.randrange(2):
            row = row.translate(str.maketrans("01", "10"))
        if all(row[:8] != r[:8] and row[8:] != r[8:] for r in rows):
            rows.append(row)
        if len(rows) == 8:
            return Task(family, tuple(rows), rng.randrange(8))
    raise ValueError("insufficient laws")


def pair_for(b, generator):
    for t in range(1000, 1256):
        laws = generator(b, t).laws
        values = [cells(laws, k) for k in PROBES]
        for i, j in combinations(PROBES, 2):
            if values[i] == values[j] and reward(laws, i) != reward(laws, j):
                return laws, i, j
    raise ValueError("no feature collision")


@lru_cache(maxsize=8192)
def records(b, laws, k):
    return table(b, laws, k)


def select(b, laws, options, p):
    return max(options, key=lambda k: predict(records(b, laws, k), p))


def measure(b, laws, p):
    first = select(b, laws, PROBES, p)
    remaining = tuple(k for k in PROBES if k != first)
    return (
        sum(reward(g, select(b, g, remaining, p)) for g in groups(laws, first) if g)
        / 64
    )


def assess(row, generator):
    b = row["block"]
    tasks = [generator(b, i) for i in range(16)]
    laws, i, j = pair_for(b, generator)

    @lru_cache(maxsize=None)
    def evaluate(p):
        scores = [measure(b, t.laws, p) for t in tasks]
        gap = predict(table(b, laws, i), p) - predict(table(b, laws, j), p)
        exact = all(
            predict(records(b, t.laws, k), p) == reward(t.laws, k)
            for t in tasks
            for k in PROBES
        )
        return dict(
            accuracy=mean(scores),
            families={tasks[k].family: mean(scores[k::2]) for k in (0, 1)},
            structure=p[:3] == target_structure(b),
            exact=exact,
            separates=gap * (reward(laws, i) - reward(laws, j)) > 0,
        )

    checkpoints = [evaluate(step["program"])["accuracy"] for step in row["trajectory"]]
    return row | dict(
        checkpoints=checkpoints,
        pair=[laws, i, j],
        results={a: evaluate(row[a]) for a in ARMS},
    )


def summarize(rows, blocks):
    if [r["block"] for r in rows] != list(blocks):
        raise ValueError("missing or duplicate block")
    stats = {}
    scores = {}
    for a in ARMS:
        v = [r["results"][a] for r in rows]
        scores[a] = {r["block"]: r["results"][a]["accuracy"] for r in rows}
        stats[a] = dict(
            accuracy=mean(scores[a].values()),
            families={
                f: mean(item["families"][f] for item in v) for f in v[0]["families"]
            },
            **{
                k: sum(item[k] for item in v)
                for k in ("structure", "exact", "separates")
            },
        )
    effects = {a: compare(scores["learned"], scores[a]) for a in ARMS[1:]}
    needed = ("random", "scrambled", "restricted")
    main = stats["learned"]
    supported = (
        all(
            passes(effects[a])
            and all(
                val > stats[a]["families"][f] for f, val in main["families"].items()
            )
            for a in needed
        )
        and min(main[k] for k in ("structure", "separates", "exact")) >= len(rows) // 2
    )
    return dict(
        stats=stats,
        effects=effects,
        supported=supported,
        curve=[
            mean(values)
            for values in zip(*(r["checkpoints"] for r in rows), strict=True)
        ],
    )


def study(calibration):
    blocks, generator = (CALIBRATION, held) if calibration else (BLOCKS, unseen)
    frozen = [trial(b) for b in blocks]
    rows = [assess(r, generator) for r in frozen]
    return dict(
        formulas=len(formulas()),
        programs=len(space()),
        summary=summarize(rows, blocks),
        rows=rows,
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--calibrate", action="store_true")
    print(json.dumps(study(parser.parse_args().calibrate), indent=2))
