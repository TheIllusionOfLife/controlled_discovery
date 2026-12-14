"""Learn hidden probe objectives with fallible, paired measurements."""

import argparse
from collections import defaultdict
from functools import lru_cache
from random import Random
from statistics import mean

from aggregate import measure, predict, space, table, unseen
from discovery import PROBES, compare, held, layout
from growth import passes
from inquiry import (
    BUDGET,
    GOALS,
    labels,
    menu,
    plan,
    predictions,
    render_report,
    transfer,
)

CALIBRATION = range(1992, 2016)
BLOCKS = range(2016, 2064)
SCENARIOS = ("clean", "noise", "shock", "stress")
ARMS = (
    "soft_planned",
    "hard_planned",
    "votes_planned",
    "soft_active",
    "hard_active",
    "soft_random",
    "hard_random",
)
BASE = 7
LIMIT = 16
MASSES = tuple(BASE ** (LIMIT - i) for i in range(LIMIT + 1))


def errors(block, goal):
    """Discrete Laplace noise with a 3/4 point mass on zero."""
    rng = Random(f"error/{block}/{goal}")

    def draw():
        if rng.randrange(4):
            return 0
        magnitude = 1
        while rng.randrange(BASE) == 0:
            magnitude += 1
        return rng.choice((-1, 1)) * magnitude

    sign = Random(f"shock/{block}/{goal}").choice((-1, 1))
    noise = [draw() for _ in range(BUDGET)]
    return dict(
        clean=[0] * BUDGET,
        noise=noise,
        stress=[8 * x for x in noise],
        shock=[sign] + [0] * (BUDGET - 1),
    )


def select_query(matrix, weights, available):
    support = [(i, w) for i, w in enumerate(weights) if w]

    def risk(k):
        by_value = defaultdict(int)
        values = matrix[k]
        for i, w in support:
            by_value[values[i]] += w
        return sum(w * w for w in by_value.values())

    return min(available, key=risk)


def investigate(matrix, programs, priority, reveal, method, order=None):
    """The only feedback path is reveal. A common priority breaks ties."""
    if method not in ("soft", "hard", "votes") or (method == "votes" and order is None):
        raise ValueError("invalid method or missing order")
    available = list(priority)
    n = len(programs)
    weights = [1] * n
    loss = [0] * n
    trace = []
    for t in range(BUDGET):
        k = select_query(matrix, weights, available) if order is None else order[t]
        if k not in available:
            raise ValueError("invalid or repeated query")
        available.remove(k)
        observed = reveal(k)
        values = matrix[k]
        step = dict(query=k, observed=observed)
        if method == "hard":
            keep = [
                int(w and v == observed) for w, v in zip(weights, values, strict=True)
            ]
            step["contradiction"] = not any(keep)
            if not step["contradiction"]:
                weights = keep
            step["survivors"] = sum(weights)
            winner = next(i for i in programs if weights[i])
        else:
            if method == "soft":
                loss = [
                    s + abs(v - observed) for s, v in zip(loss, values, strict=True)
                ]
            else:
                loss = [s + (v != observed) for s, v in zip(loss, values, strict=True)]
            best = min(loss)
            winner = next(i for i in programs if loss[i] == best)
            step["loss"] = best
            if method == "soft":
                # The likelihood is proportional to 7^(-loss). Retain full
                # integer losses for every rule, even at negligible mass.
                weights = [MASSES[s - best] if s - best <= LIMIT else 0 for s in loss]
                step["confidence"] = MASSES[0] / sum(weights)
        trace.append(step | dict(winner=winner))
    return trace


def freeze(b):
    pool = menu(b)
    matrix = [predictions(table(b, *item)) for item in pool]
    priority = list(range(len(pool)))
    Random(f"priority/{b}").shuffle(priority)
    programs = list(range(len(space())))
    Random(f"tie/{b}").shuffle(programs)
    orders = dict(
        active=None,
        planned=plan(matrix, priority, BUDGET),
        random=Random(f"passive/{b}/0").sample(priority, BUDGET),
    )
    noise = {g: errors(b, g) for g in GOALS}
    runs = {}
    for scenario in SCENARIOS:
        runs[scenario] = {}
        for g in GOALS:
            arms = {}
            for arm in ARMS:
                method, policy = arm.split("_")
                tape = iter(noise[g][scenario])

                def reveal(k):
                    return labels(*pool[k])[g] + next(tape)

                trace = investigate(
                    matrix, programs, priority, reveal, method, orders[policy]
                )
                for s in trace:
                    s["truth"] = labels(*pool[s["query"]])[g]
                first = trace[0]
                trace[-1]["kept_first"] = (
                    matrix[first["query"]][trace[-1]["winner"]] == first["observed"]
                )
                arms[arm] = trace
            runs[scenario][g] = arms
    return dict(block=b, layout=layout(b), noise=noise, runs=runs)


def recovered(initial, final, kept_first):
    return initial < 1 and final == 1 and not kept_first


def assess(row, generator):
    b = row["block"]
    tasks = [generator(b, i) for i in range(16)]
    truth = [[labels(t.laws, k) for k in PROBES] for t in tasks]
    tables = [[table(b, t.laws, k) for k in PROBES] for t in tasks]

    @lru_cache(maxsize=None)
    def values(winner):
        return [
            [predict(records, space()[winner]) for records in group] for group in tables
        ]

    @lru_cache(maxsize=None)
    def evaluate(g, winner):
        pairs = [
            ([r[g] for r in actual], estimated)
            for actual, estimated in zip(truth, values(winner), strict=True)
        ]
        stats = transfer(pairs)
        if g == "accuracy":
            stats["two_probe"] = mean(
                measure(b, t.laws, space()[winner]) for t in tasks
            )
        return stats

    for goals in row["runs"].values():
        for g, arms in goals.items():
            for trace in arms.values():
                for step in trace:
                    step.update(evaluate(g, step["winner"]))
                last = trace[-1]
                last["recovered"] = recovered(
                    trace[0]["exact"], last["exact"], last["kept_first"]
                )
    return row


def series(rows, scenario, arm, key="optimal", steps=(-1,), goals=GOALS):
    return {
        r["block"]: mean(
            r["runs"][scenario][g][arm][i][key] for i in steps for g in goals
        )
        for r in rows
    }


def time_contrasts(rows):
    def speed(a):
        return series(rows, "noise", "soft_" + a, "optimal", range(BUDGET))

    return {a: compare(speed("active"), speed(a)) for a in ("planned", "random")}


def summarize(rows, blocks):
    if [r["block"] for r in rows] != list(blocks):
        raise ValueError("missing or duplicate block")

    def diff(scenario, left, right, *args):
        return compare(
            series(rows, scenario, left, *args), series(rows, scenario, right, *args)
        )

    scenarios = {}
    for scenario in SCENARIOS:
        stats = {}
        for arm in ARMS:
            traces = [r["runs"][scenario][g][arm] for r in rows for g in GOALS]
            stats[arm] = dict(
                optimal=[mean(t[i]["optimal"] for t in traces) for i in range(BUDGET)],
                exact=[sum(t[i]["exact"] == 1 for t in traces) for i in range(BUDGET)],
                by_goal={
                    g: mean(series(rows, scenario, arm, "optimal", [-1], [g]).values())
                    for g in GOALS
                },
                two_probe=mean(
                    series(
                        rows, scenario, arm, "two_probe", [-1], ["accuracy"]
                    ).values()
                ),
                regret=mean(series(rows, scenario, arm, "regret").values()),
                contradictions=sum(
                    any(p.get("contradiction") for p in t) for t in traces
                ),
                initial_misses=sum(t[0]["exact"] < 1 for t in traces),
                recoveries=sum(t[-1]["recovered"] for t in traces),
            )
        pairs = [
            ("soft_planned", "hard_planned"),
            ("soft_planned", "votes_planned"),
            ("soft_active", "soft_planned"),
            ("soft_active", "soft_random"),
            ("soft_active", "hard_active"),
            ("soft_random", "hard_random"),
        ]
        contrasts = {a + "_minus_" + b: diff(scenario, a, b) for a, b in pairs}
        scenarios[scenario] = dict(stats=stats, contrasts=contrasts)
    primary = scenarios["noise"]["contrasts"]
    recovery = diff("shock", "soft_planned", "hard_planned", "recovered")
    return dict(
        scenarios=scenarios,
        recovery=recovery,
        active_speed=time_contrasts(rows),
        average=diff("noise", "soft_planned", "hard_planned", "optimal", range(BUDGET)),
        prediction=diff(
            "noise", "soft_planned", "hard_planned", "two_probe", [-1], ["accuracy"]
        ),
        supported=passes(primary["soft_planned_minus_hard_planned"]),
        recovery_supported=passes(recovery),
        active_supported=all(
            passes(primary["soft_active_minus_soft_" + a])
            for a in ("planned", "random")
        ),
    )


def study(calibration):
    blocks, generator = (CALIBRATION, held) if calibration else (BLOCKS, unseen)
    frozen = [freeze(b) for b in blocks]
    rows = [assess(r, generator) for r in frozen]
    return dict(summary=summarize(rows, blocks), rows=rows)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--calibrate", action="store_true")
    print(render_report(study(parser.parse_args().calibrate)))
