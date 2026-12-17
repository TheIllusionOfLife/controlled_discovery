"""Test recipient-specific counterexamples with a within-block swap."""

from collections import Counter
from random import Random
from statistics import mean

from discovery import (
    FAMILIES,
    PROBES,
    canonical,
    cells,
    choose,
    compare,
    layout,
    panel,
    practice,
    prompt,
    render,
    reward,
)
from growth import assess, curriculum, passes, revise
from pilot import seed_for

BLOCKS = range(24072, 24120)
ARMS = ("targeted", "replay", "private", "maximum")


def pool(block):
    menus = [practice(block, i % 3, 10 + i // 3) for i in range(24)]
    Random(f"counterexamples/{block}").shuffle(menus)
    return menus


def probe(block, menu, weights):
    return choose(menu.laws, PROBES, canonical(block, weights))


def pick(current, challenger, best):
    """Return a menu index and whether the reviewer actually found a win."""
    alternative = best if challenger is None else challenger
    gaps = [a - c for a, c in zip(alternative, current, strict=True)]
    if max(gaps) > 0:
        return gaps.index(max(gaps)), "maximum" if challenger is None else "win"
    for i, (c, b) in enumerate(zip(current, best, strict=True)):
        if c < b:
            return i, "fallback"
    return 0, "unavailable"


def allocate(block, menus, initial, peer, private):
    values = [[reward(t.laws, k) for k in PROBES] for t in menus]
    best = list(map(max, values))

    def scores(weights):
        return [v[probe(block, t, weights)] for t, v in zip(menus, values, strict=True)]

    peer_scores = scores(peer)
    result = []
    for w, own in zip(initial, private, strict=True):
        current = scores(w)
        result.append(
            dict(
                targeted=pick(current, peer_scores, best),
                private=pick(current, scores(own), best),
                maximum=pick(current, None, best),
            )
        )
    for i, row in enumerate(result):
        row["replay"] = result[1 - i]["targeted"]
    return result


def update_prompt(block, menu, weights):
    rows = [
        (tuple(cells(menu.laws, k)[i] for i in layout(block)), reward(menu.laws, k))
        for k in PROBES
    ]
    k = probe(block, menu, weights)
    return prompt(
        render(rows, "real"),
        f"Earlier weights {list(weights)} select row {k + 1} (counting from 1). "
        "Check that choice against these outcomes. Keep or improve the weights "
        "for future systems.\n",
    )


def learn(log, block):
    first, second, _ = curriculum(block)
    cache = {}

    def ask(key, seed, message):
        if (seed, message) not in cache:
            name = f"{block}/{key}"
            cache[seed, message] = (name, log.ask(name, seed, message))
        return cache[seed, message]

    start = [
        ask(
            f"start/{i}",
            seed_for("counter-start", block, i),
            revise(block, first, None, i),
        )
        for i in range(2)
    ]
    initial = [w for _, w in start]
    seed = seed_for("counter-review", block)
    peer = ask("review/peer", seed, revise(block, second, None))
    private = [
        ask(f"review/{i}", seed, revise(block, second, w))
        for i, w in enumerate(initial)
    ]
    menus = pool(block)
    assignments = allocate(block, menus, initial, peer[1], [w for _, w in private])
    records = []
    for i, w in enumerate(initial):
        arms = {}
        for arm in Random(f"update/{block}/{i}").sample(ARMS, len(ARMS)):
            index, source = assignments[i][arm]
            menu = menus[index]
            key, updated = ask(
                f"update/{i}/{arm}",
                seed_for("counter-update", block, i),
                update_prompt(block, menu, w),
            )
            before = probe(block, menu, w)
            after = probe(block, menu, updated)
            scores = [reward(menu.laws, k) for k in PROBES]
            arms[arm] = dict(
                menu=index,
                source=source,
                request=key,
                weights=updated,
                before=before,
                after=after,
                loss=max(scores) - scores[before],
                remaining=max(scores) - scores[after],
            )
        records.append(dict(initial=start[i], peer=peer, private=private[i], arms=arms))
    return records


def evaluate(block, record, tasks):
    weights = {"initial": record["initial"][1]} | {
        a: r["weights"] for a, r in record["arms"].items()
    }
    choices = {a: [probe(block, t, w) for t in tasks] for a, w in weights.items()}
    scores = {}
    for arm, w in weights.items():
        row = assess(block, 1 if arm != "initial" else 0, arm, w, tasks)
        for ref in ("initial", "targeted"):
            row[f"changed_from_{ref}"] = mean(
                x != y for x, y in zip(choices[arm], choices[ref], strict=True)
            )
        scores[arm] = row
    return scores


def summarize(scores):
    if set(scores) != set(BLOCKS) or any(len(pair) != 2 for pair in scores.values()):
        raise ValueError("incomplete learner pairs")

    def series(arm, metric="accuracy"):
        return {b: mean(r[arm][metric] for r in pair) for b, pair in scores.items()}

    means = {
        a: {
            k: mean(series(a, k).values())
            for k in (
                "accuracy",
                *FAMILIES,
                "changed_from_initial",
                "changed_from_targeted",
            )
        }
        for a in ("initial", *ARMS)
    }
    effects = {
        a: compare(series("targeted"), series(a)) for a in means if a != "targeted"
    }
    passed = all(passes(effects[a]) for a in ("initial", "replay", "private")) and all(
        means["targeted"][f] > means["initial"][f] for f in FAMILIES
    )
    return dict(
        means=means,
        effects=effects,
        passed=passed,
        reviewer_advantage=passed and passes(effects["maximum"]),
    )


def diagnostics(trajectories):
    rows = [r["arms"] for pair in trajectories.values() for r in pair]
    result = {}
    for a in ARMS:
        arm = [r[a] for r in rows]
        result[a] = dict(
            sources=dict(Counter(r["source"] for r in arm)),
            failed=sum(r["loss"] > 0 for r in arm),
            fixed=sum(r["loss"] > 0 and r["remaining"] == 0 for r in arm),
            worsened=sum(r["remaining"] > r["loss"] for r in arm),
            different_menu=sum(r[a]["menu"] != r["targeted"]["menu"] for r in rows),
            different_rule=sum(
                r[a]["weights"] != r["targeted"]["weights"] for r in rows
            ),
        )
    return result


def study(log):
    trajectories = {b: learn(log, b) for b in BLOCKS}
    scores = {}
    for block, pair in trajectories.items():
        tasks = panel(block)
        scores[block] = [evaluate(block, r, tasks) for r in pair]
    return dict(
        summary=summarize(scores),
        diagnostics=diagnostics(trajectories),
        trajectories=trajectories,
        scores=scores,
    )
