"""Recheck decision scores, count shared answers once and compare by layout."""

import json
import sys
from itertools import product
from math import isclose
from pathlib import Path
from statistics import mean

from matching import MODES, OBJECTIVES

LABEL = {"predict": "予測", "separate": "識別"}


def names(pairs, truth):
    valid = [(a, b) for a, b in pairs if None not in (a, b)]
    return dict(
        correct=sum(x == truth for pair in pairs for x in pair),
        invalid=sum(x is None for pair in pairs for x in pair),
        total=2 * len(pairs),
        flips=sum(a != b for a, b in valid),
        paired=len(valid),
    )


def check(row, purposes):
    goal = LABEL[row["goal"]]
    purpose = LABEL[OBJECTIVES[row["name"]]]
    if row["compatible"] != (goal == purpose):
        raise ValueError("wrong compatibility")
    expected = []
    errors = 0
    for g, p in product(row["goals"], purposes):
        if None in (g, p):
            expected.append(None)
        else:
            errors += g != goal and p != purpose
            same_correctness = (g == goal) == (p == purpose)
            expected.append(same_correctness == (goal == purpose))
    if expected != row["match"]:
        raise ValueError("wrong agreement")
    values = row["utilities"]
    direct = mean(values) if row["direct"] is None else values[row["direct"]]
    tool = values[row["tool"]]
    for mode in MODES:
        weight = row[mode].count(True) / len(row[mode])
        if not isclose(direct + weight * (tool - direct), row["scores"][mode]):
            raise ValueError("wrong utility")
    return errors


def accuracy(rows, mode):
    return mean(r[mode].count(r["compatible"]) / len(r[mode]) for r in rows)


def diagnostics(rows, truth):
    order = {k: names([r[k] for r in rows], truth) for k in ("fit", "free")}
    return dict(
        **order,
        utilities={k: mean(r["scores"][k] for r in rows) for k in rows[0]["scores"]},
        accuracy={k: accuracy(rows, k) for k in MODES},
    )


def audit(result):
    rows, purposes = result["rows"], result["purposes"]
    tasks = {}
    for r in rows:
        key = (r["layout"], r["index"], r["goal"])
        pair = (r["goals"], r["direct"])
        if tasks.setdefault(key, pair) != pair:
            raise ValueError("inconsistent shared answers")
    goals = {
        g: names([v[0] for k, v in tasks.items() if k[2] == g], label)
        for g, label in LABEL.items()
    }
    procedures = {}
    for name, target in OBJECTIVES.items():
        part = [r for r in rows if r["name"] == name]
        procedures[name] = dict(
            purpose=names([p[name] for p in purposes.values()], LABEL[target]),
            both_wrong=sum(check(r, purposes[r["layout"]][name]) for r in part),
            by_goal={
                g: diagnostics([r for r in part if r["goal"] == g], g == target)
                for g in LABEL
            },
            layouts={
                layout: {
                    m: accuracy([r for r in part if r["layout"] == layout], m)
                    for m in MODES
                }
                for layout in purposes
            },
        )
    return dict(
        goals=goals,
        invalid_direct=sum(d is None for _, d in tasks.values()),
        procedures=procedures,
    )


def usage(path):
    counts = {}
    for line in path.read_text().splitlines():
        r = json.loads(line)
        mode = r["key"].split("/")[-2] if not r["key"].endswith("/direct") else "direct"
        group = counts.setdefault(mode, dict(calls=0, input_tokens=0, output_tokens=0))
        group["calls"] += 1
        for k in ("input_tokens", "output_tokens"):
            group[k] += r[k]
    return counts


if __name__ == "__main__":
    root = Path(sys.argv[1])
    report = audit(json.loads((root / "result.json").read_text()))
    report["usage"] = usage(root / "events.jsonl")
    print(json.dumps(report, indent=2, sort_keys=True))
