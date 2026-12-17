"""Infer an unnamed objective from ranks, then test counterfactual choices."""

from random import Random
from statistics import mean

from discovery import (
    PROBES,
    WITHIN,
    canonical,
    cells,
    choose,
    compare,
    layout,
    panel,
    practice,
    render,
)
from growth import passes
from inquiry import labels
from pilot import seed_for

BLOCKS = range(24000, 24048)
GOALS = ("accuracy", "elimination")
SCALES = {"accuracy": 64, "elimination": 128}
REFERENCE = dict(accuracy=WITHIN, elimination=(0, 0, 1, 1))
INSTRUCTION = (
    "Learn to rank experiments on new systems. Each line gives a menu number "
    "and four sensor readings in fixed order. Within each menu higher reward "
    "is better. Return four integer weights from -3 through 3 in sensor order. "
    "A calculator multiplies each reading by its weight, sums the products "
    "and selects the highest score. Ties select the first.\n"
)


def ranks(values):
    return [sum(x < v for x in values) for v in values]


def outcomes(laws):
    rows = [labels(laws, k) for k in PROBES]
    return {g: [r[g] for r in rows] for g in GOALS}


def incompatible(scores):
    best = {g: max(scores[g]) for g in GOALS}
    return not any(all(scores[g][k] == best[g] for g in GOALS) for k in PROBES)


def disjoint(laws):
    return incompatible(outcomes(laws))


def demonstration(block):
    menus = []
    for i in range(128):
        task = practice(block, 0, i)
        if disjoint(task.laws):
            menus.append(task)
            if len(menus) == 2:
                return menus
    raise ValueError("insufficient informative practice menus")


def learn(log, block):
    rows = {g: [] for g in GOALS}
    for task in demonstration(block):
        scores = outcomes(task.laws)
        readings = [
            tuple(cells(task.laws, k)[i] for i in layout(block)) for k in PROBES
        ]
        for goal in GOALS:
            rows[goal].extend(zip(readings, ranks(scores[goal]), strict=True))
    calls = [("blind", None)] + [(a, g) for a in ("real", "shuffled") for g in GOALS]
    Random(f"adapt/{block}").shuffle(calls)
    rules = {a: {} for a in ("real", "shuffled", "blind")}
    for arm, goal in calls:
        key = f"{block}/{arm}" + (f"/{goal}" if goal else "")
        prompt = INSTRUCTION + render(rows[goal or GOALS[0]], arm)
        rule = canonical(block, log.ask(key, seed_for("adapt", block), prompt))
        if goal is None:
            rules[arm] = dict.fromkeys(GOALS, rule)
        else:
            rules[arm][goal] = rule
    return rules


def metrics(tasks, rules):
    rows = []
    conflicts = []
    for task in tasks:
        scores = outcomes(task.laws)
        picks = {g: choose(task.laws, PROBES, rules[g]) for g in GOALS}
        hits = {g: int(scores[g][picks[g]] == max(scores[g])) for g in GOALS}
        rows.append(
            {g: scores[g][picks[g]] / SCALES[g] for g in GOALS}
            | {f"optimal_{g}": hits[g] for g in GOALS}
        )
        if incompatible(scores):
            row = dict(
                both=int(all(hits.values())), changed=int(len(set(picks.values())) == 2)
            )
            for goal, other in zip(GOALS, reversed(GOALS), strict=True):
                cross = int(scores[goal][picks[other]] == max(scores[goal]))
                row[f"specific_{goal}"] = hits[goal] - cross
            conflicts.append(row)
    if not conflicts:
        raise ValueError("no disjoint test menus")
    return {
        k: mean(r[k] for r in group) for group in (rows, conflicts) for k in group[0]
    }


def summarize(rows):
    if set(rows) != set(BLOCKS):
        raise ValueError("incomplete blocks")
    means = {
        a: {k: mean(r[a][k] for r in rows.values()) for k in scores}
        for a, scores in rows[BLOCKS[0]].items()
    }

    def series(arm, metric):
        return {b: r[arm][metric] for b, r in rows.items()}

    effects = {
        f"{m}_vs_{a}": compare(series("real", m), series(a, m))
        for m in ("both", *GOALS)
        for a in ("shuffled", "blind")
    }
    adapted = passes(effects["both_vs_shuffled"]) and all(
        means["real"][f"specific_{g}"] > 0 for g in GOALS
    )
    useful = adapted and all(
        passes(effects[f"{g}_vs_{a}"]) for g in GOALS for a in ("shuffled", "blind")
    )
    return dict(means=means, effects=effects, adapted=adapted, useful=useful)


def study(log):
    rules = {b: learn(log, b) for b in BLOCKS}
    rows = {}
    counts = {}
    for b in BLOCKS:
        tasks = panel(b)
        counts[b] = sum(disjoint(t.laws) for t in tasks)
        policies = rules[b] | {"reference": REFERENCE}
        rows[b] = {arm: metrics(tasks, pair) for arm, pair in policies.items()}
    return dict(summary=summarize(rows), conflicts=counts, rules=rules, rows=rows)
