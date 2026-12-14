"""Compare adaptive and preplanned queries with uniform and fixed observation orders."""

import argparse
import json
from collections import Counter
from functools import lru_cache
from random import Random
from statistics import mean

from aggregate import measure, partition, predict, reductions, space, table, unseen
from discovery import PROBES, compare, groups, held, layout, practice, reward
from growth import passes
from longitudinal import course

CALIBRATION = range(1896, 1920)
BLOCKS = range(1920, 1968)
GOALS = ("accuracy", "conflict", "elimination")
ARMS = ("active", "random", "fixed", "planned")
BUDGET = 4
DRAWS = 16


def labels(laws, k):
    """Utilities computed independently of the hypothesis language."""
    left, right = groups(laws, k)
    conflict = 0
    for g in (left, right):
        for j in range(8, 16):
            zeros = sum(law[j] == "0" for law in g)
            conflict += zeros * (len(g) - zeros)
    return dict(
        accuracy=reward(laws, k),
        conflict=-conflict,
        elimination=8 * len(left) * len(right),
    )


def menu(b):
    pool = []
    for family, cycle in course(b)[:4]:
        laws = practice(b, family, 2 * cycle).laws
        pool.extend((laws, k) for k in PROBES)
    return pool


def predictions(rows):
    """Predict every program's answer on an unlabeled table."""
    parts = {}
    out = []
    for field, keys, fold, expr in space():
        if (field, keys) not in parts:
            parts[field, keys] = partition(rows, field, keys)
        out.append(reductions(parts[field, keys], expr)[fold])
    return tuple(out)


def collisions(values):
    return sum(n * n for n in Counter(values).values())


def choose(matrix, remaining, available):
    # Uniform prior on compatible programs. Divide by len(remaining) for
    # expected number of programs left after revealing a query.
    return min(available, key=lambda k: collisions(matrix[k][p] for p in remaining))


def plan(matrix, priority, budget):
    """Greedily refine the joint partition before seeing any answers."""
    available = list(priority)
    history = [()] * len(matrix[0])
    order = []
    for _ in range(budget):

        def refine(k):
            return [h + (v,) for h, v in zip(history, matrix[k], strict=True)]

        best = min(available, key=lambda k: collisions(refine(k)))
        history = refine(best)
        order.append(best)
        available.remove(best)
    return order


def investigate(matrix, programs, priority, reveal, budget, *, order=None):
    available = list(priority)
    remaining = list(programs)
    trace = []
    for step in range(budget):
        k = choose(matrix, remaining, available) if order is None else order[step]
        if k not in available:
            raise ValueError("invalid or repeated query")
        available.remove(k)
        observed = reveal(k)
        remaining = [p for p in remaining if matrix[k][p] == observed]
        if not remaining:
            raise ValueError("objective outside the program class")
        trace.append(
            dict(
                query=k,
                observed=observed,
                remaining=len(remaining),
                winner=remaining[0],
            )
        )
    return trace


def freeze(b):
    pool = menu(b)
    matrix = [predictions(table(b, *item)) for item in pool]
    priority = list(range(len(pool)))
    Random(f"priority/{b}").shuffle(priority)
    programs = list(range(len(space())))
    Random(f"tie/{b}").shuffle(programs)
    planned = plan(matrix, priority, BUDGET)
    random = [Random(f"passive/{b}/{i}").sample(priority, BUDGET) for i in range(DRAWS)]
    orders = dict(
        active=[None], random=random, fixed=[list(range(BUDGET))], planned=[planned]
    )
    traces = {}
    for goal in GOALS:

        def reveal(k):
            return labels(*pool[k])[goal]

        traces[goal] = {
            a: [
                investigate(matrix, programs, priority, reveal, BUDGET, order=o)
                for o in orders[a]
            ]
            for a in ARMS
        }
    return dict(block=b, layout=layout(b), traces=traces)


def identification_time(trace):
    """First unique survivor or budget plus one if ambiguity remains."""
    return next(
        (i for i, s in enumerate(trace, 1) if s["remaining"] == 1), len(trace) + 1
    )


def transfer(records):
    best = []
    regrets = []
    exact = []
    for actual, estimated in records:
        selected = max(range(len(estimated)), key=estimated.__getitem__)
        gap = max(actual) - actual[selected]
        best.append(int(gap == 0))
        regrets.append(gap / (max(actual) - min(actual) or 1))
        exact.append(int(list(estimated) == list(actual)))
    return dict(optimal=mean(best), regret=mean(regrets), exact=mean(exact))


def assess(row, generator):
    b = row["block"]
    tasks = [generator(b, i) for i in range(16)]
    truth = [[labels(t.laws, k) for k in PROBES] for t in tasks]
    tables = [[table(b, t.laws, k) for k in PROBES] for t in tasks]

    @lru_cache(maxsize=None)
    def values(winner):
        p = space()[winner]
        return [[predict(records, p) for records in group] for group in tables]

    @lru_cache(maxsize=None)
    def evaluate(goal, winner):
        pairs = [
            ([r[goal] for r in actual], estimated)
            for actual, estimated in zip(truth, values(winner), strict=True)
        ]
        stats = transfer(pairs)
        stats.update(
            {tasks[i].family: transfer(pairs[i::2])["optimal"] for i in (0, 1)}
        )
        if goal == "accuracy":
            stats["two_probe"] = mean(
                measure(b, t.laws, space()[winner]) for t in tasks
            )
        return stats

    scores = {}
    for goal, arms in row["traces"].items():
        scores[goal] = {}
        for a, traces in arms.items():
            curve = []
            for steps in zip(*traces, strict=True):
                samples = [evaluate(goal, s["winner"]) for s in steps]
                point = {k: mean(v[k] for v in samples) for k in samples[0]}
                point["remaining"] = mean(s["remaining"] for s in steps)
                point["unique"] = mean(int(s["remaining"] == 1) for s in steps)
                curve.append(point)
            scores[goal][a] = curve
    return row | dict(scores=scores)


def summarize(rows, blocks):
    if [r["block"] for r in rows] != list(blocks):
        raise ValueError("missing or duplicate block")

    def series(a, metric, goals=GOALS, steps=range(BUDGET)):
        return {
            r["block"]: mean(r["scores"][g][a][i][metric] for g in goals for i in steps)
            for r in rows
        }

    def effects(*args):
        active = series("active", *args)
        return {a: compare(active, series(a, *args)) for a in ARMS[1:]}

    curves = {}
    for a in ARMS:
        curves[a] = {}
        for g in GOALS:
            samples = [r["scores"][g][a] for r in rows]
            curves[a][g] = [
                {k: mean(point[k] for point in points) for k in points[0]}
                for points in zip(*samples, strict=True)
            ]
    metrics = tuple(rows[0]["scores"]["conflict"]["active"][0])
    pooled = {a: {k: mean(series(a, k).values()) for k in metrics} for a in ARMS}
    times = {
        a: {
            r["block"]: mean(
                mean(identification_time(t) for t in r["traces"][g][a]) for g in GOALS
            )
            for r in rows
        }
        for a in ARMS
    }
    primary = effects("optimal")
    support = all(passes(primary[a]) for a in ("fixed", "random"))
    return dict(
        curves=curves,
        pooled=pooled,
        primary=primary,
        identification={a: mean(v.values()) for a, v in times.items()},
        time_effects={a: compare(times["active"], times[a]) for a in ARMS[1:]},
        unique=effects("unique", GOALS, [-1]),
        supported=support,
        adaptive_advantage=passes(primary["planned"]),
        final=effects("optimal", GOALS, [-1]),
        regret=effects("regret"),
        exact=effects("exact"),
        two_probe=effects("two_probe", ["accuracy"]),
        by_goal={g: effects("optimal", [g]) for g in GOALS},
    )


def study(calibration):
    blocks, generator = (CALIBRATION, held) if calibration else (BLOCKS, unseen)
    frozen = [freeze(b) for b in blocks]
    rows = [assess(r, generator) for r in frozen]
    return dict(summary=summarize(rows, blocks), rows=rows)


def render_report(report):
    summary = json.dumps(report["summary"], indent=2)
    blocks = ",\n".join(
        json.dumps(row, separators=(",", ":")) for row in report["rows"]
    )
    return '{"summary": ' + summary + ',\n"rows": [\n' + blocks + "\n]}"


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--calibrate", action="store_true")
    print(render_report(study(parser.parse_args().calibrate)))
