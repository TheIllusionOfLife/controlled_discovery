"""Select two behaviorally distinct methods and compare with all random pairs."""

from functools import lru_cache
from itertools import permutations
from random import Random
from statistics import mean
from string import ascii_uppercase

from discovery import (
    accuracy,
    canonical,
    choose,
    compare,
    examples,
    groups,
    panel,
    practice,
    PROBES,
    render,
    run,
)
from experience import representatives, votes
from growth import development, passes
from pilot import seed_for

CALIBRATION = range(1608, 1632)
BLOCKS = range(1632, 1680)
ARMS = ("real", "scrambled", "ranked", "random")


@lru_cache(maxsize=80)
def practice_laws(b):
    return tuple(practice(b, f, i).laws for f in range(3) for i in range(2))


def signature(b, weights):
    rule = canonical(b, weights)
    path = []
    for laws in practice_laws(b):
        first = choose(laws, PROBES, rule)
        others = tuple(k for k in PROBES if k != first)
        path.append(
            (
                first,
                *(choose(g, others, rule) if g else None for g in groups(laws, first)),
            )
        )
    return tuple(path)


def slate(b):
    rules = {}
    for w in representatives(b):
        rules.setdefault(signature(b, w), w)
        if len(rules) == 12:
            return list(rules.values())
    raise ValueError("too few distinct search paths")


def selection(dev, pair):
    a, b = pair
    if a == b:
        raise ValueError("duplicate proposal")
    return a if dev[a] >= dev[b] else b


def calibrate(dev, test, ranked):
    random = mean(test[selection(dev, p)] for p in permutations(range(len(dev)), 2))
    return dict(random=random, best=max(test), ranked=test[selection(dev, ranked)])


def arrangement(b, step, available):
    rng = Random(f"slate/{b}/{step}")
    labels = list(ascii_uppercase[: len(available)])
    rng.shuffle(labels)
    mapping = dict(zip(labels, rng.sample(list(available), len(labels)), strict=True))
    return mapping, rng.sample(labels, len(labels))


def trial(log, b):
    rules = slate(b)
    packets = [examples(b, f, 0) for f in range(3)]
    rows = [r for packet in packets for r in packet]
    pairs = {
        "ranked": sorted(range(len(rules)), key=lambda i: -votes(rows, rules[i]))[:2]
    }
    positions = {}
    if log is not None:
        for arm in Random(f"order/{b}").sample(["real", "scrambled"], 2):
            pairs[arm] = []
            positions[arm] = []
            for step in (0, 1):
                available = [i for i in range(len(rules)) if i not in pairs[arm]]
                mapping, choices = arrangement(b, step, available)
                records = "\n".join(
                    f"Batch {i + 1}:\n{render(packet, 'shuffled' if arm == 'scrambled' else 'real')}"
                    for i, packet in enumerate(packets)
                )
                options = "\n".join(
                    f"{k}: {list(rules[i])}" for k, i in mapping.items()
                )
                previous = (
                    ""
                    if not step
                    else f"Your first choice was {list(rules[pairs[arm][0]])}. Choose an additional method.\n"
                )
                message = (
                    "Pick a method for choosing informative experiments on new systems. "
                    "Each row gives menu number, four readings and reward. Within a batch and menu higher reward is better. "
                    "Each method multiplies the readings by its four weights, adds the products and chooses the highest total. "
                    "We will test two methods and retain the more accurate one. Return one option letter.\n"
                    + records
                    + "\n"
                    + previous
                    + options
                )
                answer = log.ask(
                    f"{b}/{arm}/{step}",
                    seed_for("search", b, step),
                    message,
                    choices=choices,
                )
                pairs[arm].append(mapping[answer])
                positions[arm].append(
                    dict(
                        display=list(mapping).index(answer),
                        enum=choices.index(answer),
                        label=answer,
                    )
                )
    tasks = [t for f in range(3) for t in development(b, f)]
    dev = [accuracy(tasks, canonical(b, w)) for w in rules]
    return dict(
        block=b,
        rules=rules,
        pairs=pairs,
        positions=positions,
        dev=dev,
        selected={a: selection(dev, p) for a, p in pairs.items()},
    )


def assess(row):
    b = row["block"]
    tasks = panel(b)
    test = [accuracy(tasks, canonical(b, w)) for w in row["rules"]]
    controls = calibrate(row["dev"], test, row["pairs"]["ranked"])
    before = {a: mean(test[i] for i in p) for a, p in row["pairs"].items()}
    after = {a: test[i] for a, i in row["selected"].items()}
    return row | dict(
        test=test,
        best=controls["best"],
        before=before | dict(random=mean(test)),
        after=after | dict(random=controls["random"]),
    )


def calibration():
    rows = [assess(trial(None, b)) for b in CALIBRATION]
    scores = {a: mean(r["after"][a] for r in rows) for a in ("ranked", "random")}
    best = mean(r["best"] for r in rows)
    return dict(
        **scores,
        best=best,
        feasible=best - scores["random"] >= 0.03
        and scores["ranked"] - scores["random"] >= 0.02,
        rows=rows,
    )


def summarize(rows):
    if [r["block"] for r in rows] != list(BLOCKS):
        raise ValueError("missing or duplicate block")
    output = {}
    for when in ("before", "after"):
        scores = {a: {r["block"]: r[when][a] for r in rows} for a in ARMS}
        effects = {a: compare(scores["real"], scores[a]) for a in ARMS[1:]}
        output[when] = dict(
            means={a: mean(v.values()) for a, v in scores.items()}, effects=effects
        )
    output["supported"] = all(
        passes(output["after"]["effects"][a]) for a in ("scrambled", "random")
    )
    output["same_pairs"] = sum(
        set(r["pairs"]["real"]) == set(r["pairs"]["scrambled"]) for r in rows
    )
    return output


def study(log):
    frozen = [trial(log, b) for b in BLOCKS]
    rows = list(map(assess, frozen))
    return dict(summary=summarize(rows), rows=rows)


if __name__ == "__main__":
    run(study)
