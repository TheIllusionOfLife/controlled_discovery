"""Six episodes of paired selection, revision and unguided search."""

from random import Random
from statistics import mean

from discovery import (
    FAMILIES,
    WEIGHTS,
    accuracy,
    canonical,
    compare,
    panel,
    practice,
    run,
)
from growth import curriculum, development, passes, promote, revise
from pilot import seed_for

BLOCKS = range(1440, 1488)
ARMS = ("selected", "revised", "random")
STEPS = range(6)


def course(block):
    return [(family, cycle) for cycle in range(2) for family in curriculum(block)]


def validate_schedule(blocks):
    seen = set()
    for block in blocks:
        for family, cycle in course(block):
            tasks = development(block, family, cycle)
            tasks.extend(practice(block, family, 2 * cycle + i) for i in range(2))
            for task in tasks:
                key = tuple(sorted(task.laws))
                if key in seen:
                    raise ValueError("duplicate practice or development task")
                seen.add(key)
    return len(seen)


def draw(block, step):
    rng = Random(f"unguided/{block}/{step}")
    return tuple(rng.choice(WEIGHTS) for _ in range(4))


def select(block, step, prior, fresh, guided):
    tasks = development(block, *course(block)[step])
    candidates = {
        "selected": fresh,
        "revised": guided,
        "random": draw(block, step) if step else fresh,
    }
    return {
        arm: promote(block, tasks, prior[arm]["kept"] if step else None, candidate)
        for arm, candidate in candidates.items()
    }


def learn(log, block):
    snapshots = []
    for step, (family, cycle) in enumerate(course(block)):
        prior = snapshots[-1] if step else {}
        contexts = {"fresh": None}
        if step:
            contexts["guided"] = prior["revised"]["kept"]
        order = Random(f"order/longitudinal/{block}/{step}").sample(
            list(contexts), len(contexts)
        )
        proposals = {
            arm: log.ask(
                f"{block}/{step}/{arm}",
                seed_for("longitudinal", block, step),
                revise(block, family, contexts[arm], source=cycle),
            )
            for arm in order
        }
        fresh = proposals["fresh"]
        snapshots.append(
            select(block, step, prior, fresh, proposals.get("guided", fresh))
        )
    return snapshots


def evaluate(block, history):
    tasks = panel(block)
    groups = {f: [t for t in tasks if t.family == f] for f in FAMILIES}
    scores = {}
    for step, decisions in enumerate(history):
        policies = {a: decisions[a]["kept"] for a in ARMS}
        policies.update(
            fresh=decisions["selected"]["proposal"],
            proposed=decisions["revised"]["proposal"],
        )
        row = dict(block=block, step=step)
        for arm, weights in policies.items():
            if weights not in scores:
                rule = canonical(block, weights)
                values = {f: accuracy(ts, rule) for f, ts in groups.items()}
                scores[weights] = dict(accuracy=mean(values.values()), **values)
            row[arm] = scores[weights]
        yield row


def summarize(rows):
    data = {(r["block"], r["step"]): r for r in rows}
    if len(data) != len(rows) or set(data) != {(b, s) for b in BLOCKS for s in STEPS}:
        raise ValueError("missing or duplicate checkpoint")

    def series(arm, step, metric="accuracy"):
        return {b: data[b, step][arm][metric] for b in BLOCKS}

    def late_proposals(arm):
        return {b: mean(data[b, s][arm]["accuracy"] for s in (3, 4, 5)) for b in BLOCKS}

    curves = {
        a: [mean(series(a, s).values()) for s in STEPS]
        for a in (*ARMS, "fresh", "proposed")
    }
    end = series("revised", 5)
    effects = {
        "early_gain": compare(series("revised", 2), series("revised", 0)),
        "late_gain": compare(end, series("revised", 2)),
        "full_gain": compare(end, series("revised", 0)),
        "vs_selected": compare(end, series("selected", 5)),
        "vs_random": compare(end, series("random", 5)),
        "vs_fresh": compare(end, series("fresh", 5)),
        "selected_vs_random": compare(series("selected", 5), series("random", 5)),
        "guided_vs_fresh_before_selection": compare(
            late_proposals("proposed"), late_proposals("fresh")
        ),
    }
    gains = {
        label: {
            f: mean(series("revised", last, f).values())
            - mean(series("revised", first, f).values())
            for f in FAMILIES
        }
        for label, first, last in (("early_gain", 0, 2), ("late_gain", 2, 5))
    }

    def improved(label):
        return passes(effects[label]) and min(gains[label].values()) > 0

    return dict(
        curves=curves,
        effects=effects,
        family_gains=gains,
        replicated=improved("early_gain"),
        continued=improved("late_gain"),
        revision_advantage=passes(effects["vs_selected"])
        and passes(effects["vs_random"]),
    )


def study(log):
    count = validate_schedule(BLOCKS)
    frozen = {b: learn(log, b) for b in BLOCKS}
    rows = [r for b, history in frozen.items() for r in evaluate(b, history)]
    promotions = {
        arm: [
            sum(
                history[s][arm]["after"] > history[s][arm]["before"]
                for history in frozen.values()
            )
            for s in STEPS[1:]
        ]
        for arm in ARMS
    }
    return dict(
        summary=summarize(rows),
        promotions=promotions,
        practice_and_development_tasks=count,
        trajectories=frozen,
        checkpoints=rows,
    )


if __name__ == "__main__":
    run(study)
