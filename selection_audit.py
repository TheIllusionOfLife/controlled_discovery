"""Verify all instrument scores and count order effects without pooling calls."""

import json
import sys
from collections import Counter
from itertools import product
from math import isclose
from pathlib import Path
from statistics import mean

import selection as study
from applicability import library
from matching_audit import usage

TAGS = {"learned": "予測", "counter": "識別", "self": "その他"}


def describe(groups, truth):
    counts = Counter(x for group in groups for x in group)
    complete = [g for g in groups if None not in g]
    return dict(
        total=counts.total(),
        invalid=counts.pop(None, 0),
        correct=counts[truth],
        counts=dict(counts),
        complete=len(complete),
        changed=sum(len(set(g)) > 1 for g in complete),
    )


def score(probe, targets, goal):
    if goal in ("predict", "one"):
        columns = targets if goal == "predict" else targets[:1]
        return mean(
            max(
                sum(
                    mapping[int(c)] == value
                    for c, value in zip(probe, column, strict=True)
                )
                for mapping in product("01", repeat=4)
            )
            / len(column)
            for column in columns
        )
    colors = Counter(
        c
        for c, t in zip(probe, targets[0], strict=True)
        if goal == "separate" or t == "1"
    )
    n = colors.total()
    return sum(count * (n - count) for count in colors.values()) / (n * (n - 1))


def check(row, purposes, probes, targets):
    values = [score(p, targets, row["goal"]) for p in probes]
    if any(not isclose(a, b) for a, b in zip(values, row["utilities"], strict=True)):
        raise ValueError("inconsistent utility")
    expected = []
    for label, a, b in product(row["goals"], purposes["learned"], purposes["counter"]):
        candidates = [
            name
            for name, value in (("learned", a), ("counter", b))
            if value == label and label != "その他"
        ]
        if None in (label, a, b):
            expected.append(None)
        else:
            expected.append(candidates[0] if len(candidates) == 1 else "self")
    if row["match"] != expected:
        raise ValueError("inconsistent route")
    direct = mean(values) if row["direct"] is None else values[row["direct"]]
    for mode in study.MODES:
        decisions = {"direct": ["self"], "oracle": [row["truth"]]}.get(
            mode, row.get(mode)
        )
        distribution = Counter(decisions)
        utility = sum(
            count * (values[row["tools"][name]] if name in row["tools"] else direct)
            for name, count in distribution.items()
        ) / len(decisions)
        if not isclose(utility, row["scores"][mode]):
            raise ValueError("inconsistent score")


def declines(row, purposes):
    reasons = Counter()
    for g, a, b in product(row["goals"], purposes["learned"], purposes["counter"]):
        if None in (g, a, b):
            continue
        if g == "その他":
            reasons["other"] += 1
        elif a == b == g:
            reasons["collision"] += 1
        elif g not in (a, b):
            reasons["missing"] += 1
    return reasons


def audit(result):
    rows = result["rows"]
    purposes = result["purposes"]
    rules = library()
    seen = set()
    for r in rows:
        key = r["layout"], r["index"], r["goal"]
        if key in seen:
            raise ValueError("duplicate task")
        seen.add(key)
        probes, targets, _, _ = study.panel(r["layout"], r["index"], rules[r["layout"]])
        check(r, purposes[r["layout"]], probes, targets)
    goals = {}
    for goal, truth in study.TRUTH.items():
        part = [r for r in rows if r["goal"] == goal]
        reasons = sum((declines(r, purposes[r["layout"]]) for r in part), Counter())
        if reasons.total() != sum(r["match"].count("self") for r in part):
            raise ValueError("inconsistent decline counts")
        goals[goal] = dict(
            declines=dict(reasons),
            name=describe([r["goals"] for r in part], TAGS[truth]),
            free=describe([r["free"] for r in part], truth),
            match=describe([r["match"] for r in part], truth),
            optimal=mean(max(r["utilities"]) for r in part),
            self_optimal=sum(
                r["scores"]["direct"] == max(r["utilities"]) for r in part
            ),
        )
    purpose = {
        k: describe([p[k] for p in purposes.values()], TAGS[k])
        for k in ("learned", "counter")
    }
    invalid = sum(r["direct"] is None for r in rows)
    invalid += sum(v["invalid"] for v in purpose.values())
    invalid += sum(v[m]["invalid"] for v in goals.values() for m in ("name", "free"))
    layouts = {}
    for layout in purposes:
        part = [r for r in rows if r["layout"] == layout]
        layouts[layout] = {
            m: mean(r[m].count(r["truth"]) / len(r[m]) for r in part)
            for m in ("free", "match", "fixed")
        }
    return dict(purpose=purpose, goals=goals, layouts=layouts, invalid=invalid)


if __name__ == "__main__":
    root = Path(sys.argv[1])
    report = audit(json.loads((root / "result.json").read_text()))
    path = root / "events.jsonl"
    report["usage"] = usage(path)
    report["max_input"] = max(
        json.loads(line)["input_tokens"] for line in path.read_text().splitlines()
    )
    print(json.dumps(report, indent=2, sort_keys=True, ensure_ascii=False))
