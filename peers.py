"""Control access to a peer's previous rule under equal proposal budgets."""

from collections import Counter
from random import Random
from statistics import mean

from benchmark import digest
from discovery import compare, panel, run
from growth import assess, curriculum, development, passes, promote, revise
from pilot import seed_for

BLOCKS = range(1392, 1416)
ARMS = ("mutual", "matched", "one_way", "private")


def requests(arm, previous):
    if arm not in ARMS:
        raise ValueError(arm)
    focal, peer = previous
    if arm == "private":
        return (0, focal, None), (1, None, None)
    return (0, focal, peer), (
        int(arm != "matched"),
        peer,
        focal if arm != "one_way" else None,
    )


def second_context(arm, previous, first):
    if arm == "private":
        return 1, first, None
    return requests(arm, previous)[1]


def call_key(message, seed):
    return digest(f"{seed}/{message}")


def round_updates(log, block, step, states):
    episode = curriculum(block)[step]
    dev = [development(block, episode, source) for source in (0, 1)]
    cache = {}

    def update(role, context):
        source, previous, advice = context
        message = revise(block, episode, previous, source, advice)
        seed = seed_for("peers", block, step, role)
        key = call_key(message, seed)
        if key not in cache:
            cache[key] = log.ask(key, seed, message)
        return dict(
            key=key,
            source=source,
            previous=previous,
            advice=advice,
            **promote(block, dev[source], previous, cache[key]),
        )

    changes = {}
    for arm in Random(f"peer-order/{block}/{step}").sample(ARMS, len(ARMS)):
        prior = states[arm]
        first = update(0, requests(arm, prior)[0])
        second = update(1, second_context(arm, prior, first["kept"]))
        changes[arm] = (first, second)
    if step < 2 and changes["mutual"][0] != changes["one_way"][0]:
        raise ValueError("response reached focal learner before round three")
    return changes


def learn(log, block):
    states = dict.fromkeys(ARMS, (None, None))
    rounds = []
    for step in range(3):
        changes = round_updates(log, block, step, states)
        for arm, (first, second) in changes.items():
            states[arm] = (
                (second["kept"], None)
                if arm == "private"
                else (first["kept"], second["kept"])
            )
        rounds.append(
            dict(
                episode=curriculum(block)[step],
                changes=changes,
                checkpoint={arm: v[0] for arm, v in states.items()},
            )
        )
    return rounds


def compare_curves(rows):
    index = {(r["block"], r["arm"], r["step"]): r["accuracy"] for r in rows}
    expected = {(b, a, s) for b in BLOCKS for a in ARMS for s in range(3)}
    if len(index) != len(rows) or set(index) != expected:
        raise ValueError("missing or duplicate checkpoint")
    curves = {a: [mean(index[b, a, i] for b in BLOCKS) for i in range(3)] for a in ARMS}

    def effects(steps):
        scores = {
            a: {b: mean(index[b, a, i] for i in steps) for b in BLOCKS} for a in ARMS
        }
        return {a: compare(scores["mutual"], scores[a]) for a in ARMS if a != "mutual"}

    average = effects((1, 2))
    final = effects((2,))
    passed = all(
        passes(average[a]) and final[a]["mean"] > 0 for a in ("private", "matched")
    )
    return dict(
        curves=curves,
        average_minus=average,
        final_minus=final,
        passed=passed,
        reciprocal=passes(final["one_way"]),
    )


def study(log):
    frozen = {b: learn(log, b) for b in BLOCKS}
    rows = []
    usage = Counter()
    for block, rounds in frozen.items():
        tasks = panel(block)
        for step, snapshot in enumerate(rounds):
            for arm, weights in snapshot["checkpoint"].items():
                rows.append(assess(block, step, arm, weights, tasks))
                usage[arm] += len(snapshot["changes"][arm])
    return dict(
        summary=compare_curves(rows),
        logical_calls=usage,
        trajectories=frozen,
        checkpoints=rows,
    )


if __name__ == "__main__":
    run(study)
