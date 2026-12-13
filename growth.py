"""Paired longitudinal policy revision with a selection-only counterfactual."""

from itertools import permutations
from random import Random
from statistics import mean

from discovery import (
    FAMILIES,
    accuracy,
    canonical,
    compare,
    examples,
    panel,
    practice,
    prompt,
    render,
    run,
    seed_for,
)

BLOCKS = range(1296, 1320)
ARMS = ("reset", "selected", "revised")


def curriculum(block):
    return list(permutations(range(3)))[block % 6]


def development(block, episode, source=0):
    return [practice(block, episode, 100 + source * 8 + i) for i in range(8)]


def promote(block, tasks, previous, proposal):
    before = None if previous is None else accuracy(tasks, canonical(block, previous))
    after = accuracy(tasks, canonical(block, proposal))
    kept = proposal if before is None or after > before else previous
    return dict(before=before, after=after, kept=kept, proposal=proposal)


def revise(block, episode, previous, source=0, advice=None):
    notes = ""
    if previous is not None:
        notes += f"Earlier retained weights: {list(previous)}. Keep or improve them.\n"
    if advice is not None:
        notes += f"Another proposed method: {list(advice)}. Use it only if helpful.\n"
    return prompt(render(examples(block, episode, source), "real"), notes)


def assess(block, step, arm, weights, tasks=None):
    if tasks is None:
        tasks = panel(block)
    rule = canonical(block, weights)
    scores = {
        name: accuracy([t for t in tasks if t.family == name], rule)
        for name in FAMILIES
    }
    return dict(
        block=block,
        step=step,
        arm=arm,
        weights=weights,
        accuracy=mean(scores.values()),
        **scores,
    )


def learn(log, block):
    history = []
    old = None
    selected = None
    for step, episode in enumerate(curriculum(block)):
        tasks = development(block, episode)
        contexts = {"reset": None}
        if step:
            contexts["revised"] = old
        candidates = {}
        for key in Random(f"revision/{block}/{step}").sample(
            list(contexts), len(contexts)
        ):
            candidates[key] = log.ask(
                f"{block}/{step}/{key}",
                seed_for("growth", block, step),
                revise(block, episode, contexts[key]),
            )
        fresh = candidates["reset"]
        selection = promote(block, tasks, selected, fresh)
        revision = promote(block, tasks, old, candidates.get("revised", fresh))
        old = revision["kept"]
        selected = selection["kept"]
        history.append(
            dict(episode=episode, reset=fresh, selected=selection, revised=revision)
        )
    return history


def passes(delta):
    return delta["mean"] >= 0.02 and delta["low"] > 0


def summarize(rows):
    index = {(r["block"], r["arm"], r["step"]): r for r in rows}
    expected = {(b, a, s) for b in BLOCKS for a in ARMS for s in range(3)}
    if len(index) != len(rows) or set(index) != expected:
        raise ValueError("missing or duplicate checkpoint")

    def series(arm, step, metric="accuracy"):
        return {b: index[b, arm, step][metric] for b in BLOCKS}

    curves = {a: [mean(series(a, i).values()) for i in range(3)] for a in ARMS}
    end = series("revised", 2)
    initial = compare(end, series("revised", 0))
    selection = compare(end, series("selected", 2))
    family_gain = {
        f: mean(series("revised", 2, f).values())
        - mean(series("revised", 0, f).values())
        for f in FAMILIES
    }
    growth = passes(initial) and min(family_gain.values()) > 0
    return dict(
        curves=curves,
        final_minus_initial=initial,
        final_minus_selected=selection,
        final_minus_reset=compare(end, series("reset", 2)),
        family_gain=family_gain,
        cumulative=growth,
        revision_supported=growth and passes(selection),
    )


def study(log):
    frozen = {b: learn(log, b) for b in BLOCKS}
    rows = []
    for block, history in frozen.items():
        tasks = panel(block)
        for step, snapshot in enumerate(history):
            for arm in ARMS:
                weights = snapshot[arm] if arm == "reset" else snapshot[arm]["kept"]
                rows.append(assess(block, step, arm, weights, tasks))
    return dict(summary=summarize(rows), trajectories=frozen, checkpoints=rows)


if __name__ == "__main__":
    run(study)
