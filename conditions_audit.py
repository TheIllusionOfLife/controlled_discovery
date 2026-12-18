"""Check the factorial grid, instrument utilities and paired scope transitions."""

import json
import sys
from collections import defaultdict
from itertools import product
from math import isclose
from pathlib import Path
from statistics import mean

import conditions as study
from applicability import library
from matching_audit import usage
from selection_audit import score

MODES = ("fields", "flat", "free")
TRUTH = {"predict": "learned", "separate": "counter", "one": "self", "within": "self"}


def compare(pairs, mode):
    total = both = changed = stable = invalid = 0
    for left, right in pairs:
        for a, b in zip(left[mode], right[mode], strict=True):
            total += 1
            if a is None or b is None:
                invalid += 1
                continue
            both += a == left["truth"] and b == right["truth"]
            changed += a != b
            stable += a == b
    return dict(total=total, both=both, changed=changed, stable=stable, invalid=invalid)


def edges(table):
    for (o, t, p), row in table.items():
        if not o:
            name = "metric_decline" if t and p else "metric_switch"
            yield name, row, table[1, t, p]
        if not t:
            yield "unused_target" if o else "target", row, table[o, 1, p]
        if not p:
            yield "population" if o else "unused_population", row, table[o, t, 1]


def check(row, utilities, instruments):
    o, t, p = row["bits"]
    goal = (("predict", "one")[t], ("separate", "within")[p])[o]
    if row["goal"] != goal or row["truth"] != TRUTH[goal]:
        raise ValueError("wrong objective")
    values = utilities[goal]
    if instruments != row["tools"] or any(
        not isclose(x, y) for x, y in zip(values, row["utilities"], strict=True)
    ):
        raise ValueError("wrong instrument or utility")
    extracted = row["extracted"]
    actions = []
    for metric, target, pop in product(
        extracted["objective"], extracted["target"], extracted["population"]
    ):
        relevant = target if metric == 0 else pop
        if metric is None or relevant is None:
            actions.append(None)
        elif relevant:
            actions.append("self")
        else:
            actions.append(("learned", "counter")[metric])
    if row["fields"] != actions:
        raise ValueError("wrong field route")
    direct = mean(values) if row["direct"] is None else values[row["direct"]]
    outcomes = {
        None: direct,
        "self": direct,
        **{k: values[v] for k, v in instruments.items()},
    }
    for mode in (*study.POLICIES, "direct", "oracle"):
        decisions = {"direct": ["self"], "oracle": [row["truth"]]}.get(
            mode, row.get(mode)
        )
        if not isclose(mean(outcomes[x] for x in decisions), row["scores"][mode]):
            raise ValueError("wrong policy score")


def accuracy(rows):
    return {m: mean(r[m].count(r["truth"]) / len(r[m]) for r in rows) for m in MODES}


def sensitivity(groups):
    valid = [group for group in groups if None not in group]
    return dict(
        changed=sum(len(set(group)) > 1 for group in valid),
        complete=len(valid),
        invalid=sum(group.count(None) for group in groups),
    )


def audit(result):
    rows = result["rows"]
    rules = library()
    panels = defaultdict(dict)
    for row in rows:
        panels[row["layout"], row["style"]][tuple(row["bits"])] = row
    if (
        len(rows) != 80
        or set(panels) != set(product(rules, range(2)))
        or any(set(table) != set(study.BITS) for table in panels.values())
    ):
        raise ValueError("incomplete or duplicated grid")
    pairs = defaultdict(list)
    for (layout, style), table in panels.items():
        probes, targets, _, _ = study.panel(layout, style, rules[layout])
        utilities = {g: [score(p, targets, g) for p in probes] for g in TRUTH}
        instruments = {
            a: utilities[g].index(max(utilities[g]))
            for g, a in TRUTH.items()
            if a != "self"
        }
        for row in table.values():
            check(row, utilities, instruments)
        for name, left, right in edges(table):
            pairs[name].append((left, right))
    extraction = {}
    for i, field in enumerate(study.FIELDS):
        extraction[field] = dict(
            **sensitivity([r["extracted"][field] for r in rows]),
            correct=sum(r["extracted"][field].count(r["bits"][i]) for r in rows),
            by_style=[
                sum(
                    r["extracted"][field].count(r["bits"][i])
                    for r in rows
                    if r["style"] == s
                )
                for s in range(2)
            ],
        )
    orders = {m: sensitivity([r[m] for r in rows]) for m in ("flat", "free")}
    invalid = sum(r["direct"] is None for r in rows) + sum(
        v["invalid"] for v in (*orders.values(), *extraction.values())
    )
    return dict(
        extraction=extraction,
        population_by_order={
            g: [
                sum(
                    r["extracted"]["population"][j] == r["bits"][2]
                    for r in rows
                    if r["goal"] == g
                )
                for j in range(2)
            ]
            for g in ("separate", "within")
        },
        orders=orders,
        invalid=invalid,
        pairs={
            name: {m: compare(group, m) for m in MODES} for name, group in pairs.items()
        },
        layouts={k: accuracy([r for r in rows if r["layout"] == k]) for k in rules},
        styles={
            str(i): accuracy([r for r in rows if r["style"] == i]) for i in range(2)
        },
    )


if __name__ == "__main__":
    root = Path(sys.argv[1])
    report = audit(json.loads((root / "result.json").read_text()))
    path = root / "events.jsonl"
    report["usage"] = usage(path)
    report["max_input"] = max(
        json.loads(line)["input_tokens"] for line in path.read_text().splitlines()
    )
    print(json.dumps(report, indent=2, sort_keys=True))
