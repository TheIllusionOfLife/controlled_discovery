"""Does changing memory access improve a proposal before any validation?"""

from functools import lru_cache
from itertools import combinations, product
from random import Random
from statistics import mean

from discovery import (
    FAMILIES,
    WEIGHTS,
    canonical,
    compare,
    examples,
    layout,
    panel,
    prompt,
    render,
    run,
)
from growth import assess, development, passes, promote, revise
from longitudinal import course, validate_schedule
from pilot import seed_for
from search_control import direction

BLOCKS = range(1536, 1584)
ARMS = (
    "none",
    "retained",
    "outcomes",
    "observations",
    "explanation",
    "scrambled",
    "hybrid",
    "ranker",
    "current_fit",
    "first_fit",
    "third_fit",
)


@lru_cache(maxsize=48)
def representatives(block):
    """One legal representative of each direction, with fixed tie order."""
    channels = layout(block)
    inverse = tuple(channels.index(i) for i in range(4))
    reps = {}
    for weights in product(WEIGHTS, repeat=4):
        d = direction(tuple(weights[i] for i in inverse))
        reps.setdefault(d, weights)
    rules = sorted(reps.values())
    Random(f"ties-{block}").shuffle(rules)
    return tuple(rules)


def votes(rows, weights):
    if not rows or len(rows) % 8:
        raise ValueError("expected complete menus")
    total = 0
    for start in range(0, len(rows), 8):
        scored = [
            (sum(a * b for a, b in zip(weights, x, strict=True)), y)
            for x, y in rows[start : start + 8]
        ]
        for (left, u), (right, v) in combinations(scored, 2):
            value = (left - right) * (u - v)
            total += (value > 0) - (value < 0)
    return total


def fit(block, rows):
    return max(representatives(block), key=lambda w: votes(rows, w))


def records(history):
    lines = []
    for step, h in enumerate(history, 1):
        lines.append(
            f"Trial {step}: proposal {list(h['proposal'])} scored {h['after']}; previous score {h['before']}; retained {list(h['kept'])}."
        )
    return "\n".join(lines) + "\n"


def explain_prompt(history):
    return (
        "A scientist ranks experiments with four integer weights in fixed sensor order. "
        "Each trial compares prediction accuracy on fresh development tasks. Higher is better. "
        "Explain which changes helped or failed and what to try next in one sentence under 40 words. "
        "Do not infer a cause from a tie.\n" + records(history)
    )


def decision_prompts(packets, history, note, statistical):
    if len(packets) != 6 or len(history) != 5:
        raise ValueError("expected five past trials and one new packet")
    current = render(packets[-1], "real")

    def archive(mode):
        return (
            "".join(
                f"Earlier episode {i}:\n{render(rows, mode)}\n"
                for i, rows in enumerate(packets[:-1], 1)
            )
            + "Current episode:\n"
        )

    incumbent = history[-1]["kept"]
    return {
        "none": prompt(current),
        "retained": prompt(
            current,
            f"Earlier retained weights: {list(incumbent)}. Keep or improve them.\n",
        ),
        "outcomes": prompt(current, records(history)),
        "observations": prompt(current, archive("real")),
        "explanation": prompt(current, f"Earlier reflection: {note}\n"),
        "scrambled": prompt(current, archive("shuffled")),
        "hybrid": prompt(
            current,
            f"Weights fitted to the observations: {list(statistical)}. Keep or improve them.\n",
        ),
    }


def expose(log, block):
    packets = []
    history = []
    incumbent = None
    for step, (family, cycle) in enumerate(course(block)):
        packets.append(examples(block, family, cycle))
        if step == 5:
            break
        candidate = log.ask(
            f"{block}/history/{step}",
            seed_for("memory", block, step),
            revise(block, family, incumbent, cycle),
        )
        decision = promote(
            block, development(block, family, cycle), incumbent, candidate
        )
        history.append(decision)
        incumbent = decision["kept"]
    note = log.ask(
        f"{block}/note", seed_for("note", block), explain_prompt(history), note=True
    )
    rows = [r for packet in packets for r in packet]
    weights = {
        "ranker": fit(block, rows),
        "current_fit": fit(block, packets[-1]),
        "first_fit": fit(block, packets[0]),
        "third_fit": fit(block, rows[:48]),
    }
    prompts = decision_prompts(packets, history, note, weights["ranker"])
    for arm in Random(f"memory/{block}").sample(list(prompts), len(prompts)):
        weights[arm] = log.ask(
            f"{block}/{arm}", seed_for("memory", block, 5), prompts[arm]
        )
    return dict(history=history, note=note, proposals=weights)


def summarize(rows):
    data = {(r["block"], r["arm"]): r["accuracy"] for r in rows}
    if len(data) != len(rows) or set(data) != {(b, a) for b in BLOCKS for a in ARMS}:
        raise ValueError("incomplete or duplicate arm")
    scores = {a: {b: data[b, a] for b in BLOCKS} for a in ARMS}
    comparisons = [
        ("observations", "none"),
        ("observations", "scrambled"),
        ("observations", "retained"),
        ("retained", "none"),
        ("outcomes", "none"),
        ("explanation", "none"),
        ("explanation", "outcomes"),
        ("ranker", "observations"),
        ("ranker", "current_fit"),
        ("hybrid", "ranker"),
        ("ranker", "first_fit"),
    ]
    effects = {f"{a}_minus_{b}": compare(scores[a], scores[b]) for a, b in comparisons}
    return dict(
        means={a: mean(values.values()) for a, values in scores.items()},
        effects=effects,
        memory_supported=all(
            passes(effects[f"observations_minus_{b}"]) for b in ("none", "scrambled")
        ),
        ranker_memory=passes(effects["ranker_minus_current_fit"]),
        ranker_growth=passes(effects["ranker_minus_first_fit"]),
        model_added_value=passes(effects["hybrid_minus_ranker"]),
    )


def study(log):
    validate_schedule(BLOCKS)
    frozen = {b: expose(log, b) for b in BLOCKS}
    results = []
    for block, trial in frozen.items():
        tasks = panel(block)
        for arm in ARMS:
            weights = trial["proposals"][arm]
            scores = assess(block, 5, arm, weights, tasks)
            scores["direction"] = direction(canonical(block, weights))
            results.append(scores)
    summary = summarize(results)
    summary["by_arm"] = {}
    for arm in ARMS:
        subset = [r for r in results if r["arm"] == arm]
        summary["by_arm"][arm] = dict(
            constant=sum(r["direction"] == (0, 0) for r in subset),
            **{f: mean(r[f] for r in subset) for f in FAMILIES},
        )
    directions = {(r["block"], r["arm"]): r["direction"] for r in results}
    summary["hybrid_repeats"] = sum(
        directions[b, "ranker"] == directions[b, "hybrid"] for b in BLOCKS
    )
    return dict(summary=summary, trajectories=frozen, proposals=results)


if __name__ == "__main__":
    run(study)
