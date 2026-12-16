"""Combine two learned laboratory tests and compare with sequential practice."""

import json
from random import Random
from statistics import mean

from benchmark import digest
from discovery import ROOT, compare
from pilot import seed_for
from specialties import FIELDS, FRESH, RULES, matches, mixed, predictions, pure, table

SOURCE = "ee6825e389b7cd4ddafacb7dfbcb7907a94d157efec699f93342bb2e8bf71cf4"
ARMS = ("exchange", "private", "shuffled", "own")
OPERATORS = {"&": set.intersection, "|": set.union, "^": set.symmetric_difference}
PROGRAMS = RULES + tuple(
    a + op + b for a in RULES for b in RULES if a[0] != b[0] for op in OPERATORS
)


def source():
    text = (ROOT / "evidence/readout26.json").read_text()
    if digest(text) != SOURCE:
        raise ValueError("specialist source changed")
    return json.loads(text)["histories"]["table"]


def demos(b):
    tasks = mixed(b, "bridge", 24)
    return [tasks[0], next(t for t in tasks if t.answer != tasks[0].answer)]


def test_labs(b):
    seen = {t.readings for t in demos(b)}
    for n in range(100):
        tasks = mixed(b, f"held/{n}", 24)
        if all(t.readings not in seen for t in tasks):
            return tasks
    raise RuntimeError("overlapping demonstrations")


def select(task, program):
    if program not in PROGRAMS:
        raise ValueError("unknown program")
    ids = matches(task.readings, program[:2])
    if len(program) > 2:
        ids = OPERATORS[program[2]](ids, matches(task.readings, program[3:]))
    return min(ids, default=0)


def accuracy(tasks, program):
    return mean(select(t, program) == t.answer for t in tasks)


def merge_prompt(tasks, first, second):
    history = first if second is None else f"{first}, {second}"
    return (
        "Predict which device responds among 1,2,3,4 in new labs. "
        "Each sensor lists the device numbers that changed (+) or stayed equal (-). "
        "A test is a sensor letter and sign. It selects the numbers in that list. "
        "Return a reusable program: one test, or two tests of different sensors "
        "joined by | (in either set), ^ (in exactly one set) or & (in both sets). "
        "Use the smallest selected number, or 1 if empty. "
        "You may reuse or revise earlier tests. Maximize accuracy on future labs.\n"
        f"Earlier tests: {history}\n"
        + "\n".join(table(t) + f" answer={t.answer + 1}" for t in tasks)
    )


def train(log, b, start, history):
    other = next(f for f in FIELDS if f != start)
    first = history[start]["trained"]["second"]
    peer = history[other]["trained"]["second"]
    prior = first
    private = []
    for stage in ("first", "second"):
        options = Random(f"lab-order/{b}/{stage}").sample(RULES, len(RULES))
        msg = predictions(pure(b, stage, 4, other), "trained", prior, options)
        key = f"{b}/{start}/private/{stage}"
        prior = log.ask(key, seed_for("labs", b, stage), msg, programs=options)
        private.append(dict(key=key, rule=prior))
    offers = dict(
        exchange=peer,
        private=prior,
        shuffled=history[other]["shuffled"]["second"],
        own=None,
    )
    rng = Random(f"combine/{b}/{start}")
    order = rng.sample(PROGRAMS, len(PROGRAMS))
    tasks = demos(b)
    cache = {}
    arms = {}
    for arm in rng.sample(ARMS, len(ARMS)):
        msg = merge_prompt(tasks, first, offers[arm])
        if msg not in cache:
            key = f"{b}/{start}/merge/{arm}"
            program = log.ask(key, seed_for("combine", b, start), msg, programs=order)
            cache[msg] = dict(key=key, program=program)
        arms[arm] = cache[msg]
    return dict(
        start=start,
        first=first,
        peer=peer,
        private_second=prior,
        private=private,
        offers=offers,
        arms=arms,
    )


def evaluate(row, tasks):
    a, b = row["first"], row["peer"]
    scores = {k: accuracy(tasks, v["program"]) for k, v in row["arms"].items()}
    scores["best"] = max(accuracy(tasks, a), accuracy(tasks, b))
    scores["intersection"] = mean(
        min(matches(t.readings, a) & matches(t.readings, b), default=0) == t.answer
        for t in tasks
    )
    return scores


def summarize(scores):
    if set(scores) != set(FRESH) or any(len(rows) != 2 for rows in scores.values()):
        raise ValueError("incomplete paired blocks")
    series = {
        a: {b: mean(r[a] for r in rows) for b, rows in scores.items()}
        for a in (*ARMS, "best", "intersection")
    }
    means = {a: mean(values.values()) for a, values in series.items()}
    effects = {
        a: compare(series["exchange"], values)
        for a, values in series.items()
        if a != "exchange"
    }

    def passes(a):
        return effects[a]["mean"] >= 0.10 and effects[a]["low"] > 0

    combined = means["exchange"] >= 0.70 and all(
        passes(a) for a in ("own", "best", "shuffled")
    )
    return dict(
        means=means,
        effects=effects,
        combined=combined,
        social=combined and passes("private"),
        beyond_intersection=combined and passes("intersection"),
    )


def study(log):
    h = source()
    histories = {b: [train(log, b, f, h[str(b)]) for f in FIELDS] for b in FRESH}
    scores = {}
    for b, pair in histories.items():
        tasks = test_labs(b)
        scores[b] = [evaluate(r, tasks) for r in pair]
    return dict(
        acquisition_sha256=SOURCE,
        same_history={
            a: sum(
                r["offers"][a] == r["peer"] for pair in histories.values() for r in pair
            )
            for a in ("private", "shuffled")
        },
        summary=summarize(scores),
        histories=histories,
        scores=scores,
    )
