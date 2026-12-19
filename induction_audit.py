"""Independently rescore instruments and compare matched procedure swaps."""

import json
import sys
from collections import Counter
from itertools import product
from math import isclose
from pathlib import Path
from statistics import mean

import induction as study
from selection_audit import score


def note_stats(rows):
    texts = [row["response"].strip() for row in rows]
    return dict(
        count=len(rows),
        empty=texts.count(""),
        capped=sum(row["reason"] == "length" for row in rows),
        clipped=sum(len(t) > 140 for t in texts),
        distinct=len({t[:140] for t in texts}),
    )


def paired(pairs, arm):
    both = changed = invalid = total = 0
    for a, b in pairs:
        for x, y in zip(a["actions"][arm], b["actions"][arm], strict=True):
            total += 1
            if None in (x, y):
                invalid += 1
                continue
            changed += x != y
            both += x == a["truth"] and y == b["truth"]
    return dict(total=total, both=both, changed=changed, invalid=invalid)


def rescore(row):
    index = row["index"]
    metric, target, pop = study.CASES[index]
    goal = (("predict", "one")[target], ("separate", "within")[pop])[metric]
    world = study.WORLDS[row["world"]]
    probes, targets = study.observations(index + 8)
    values = [score(p, targets, goal) for p in probes]
    direct = mean(values) if row["direct"] is None else values[row["direct"]]
    scores = {None: direct, "自力": direct}
    truth = "自力"
    for k, g in zip(("甲", "乙"), world, strict=True):
        selected = max(range(4), key=lambda i: score(probes[i], targets, g))
        scores[k] = values[selected]
        if values[selected] == max(values):
            truth = k
    if (goal, index % 4, truth) != (row["goal"], row["fold"], row["truth"]):
        raise ValueError("wrong truth or held-out assignment")
    for arm, actions in dict(**row["actions"], direct=["自力"], oracle=[truth]).items():
        actual = mean(scores[a] for a in actions)
        if not isclose(actual, row["scores"][arm]):
            raise ValueError("utility mismatch")


def audit(result):
    rows = result["rows"]
    grid = {(r["index"], r["world"]): r for r in rows}
    if len(rows) != 64 or set(grid) != set(product(range(8), repeat=2)):
        raise ValueError("incomplete or duplicate grid")
    for row in rows:
        rescore(row)
    pairs = [(grid[i, w], grid[i, w + 1]) for i, w in product(range(8), range(0, 8, 2))]
    report = {}
    for arm in (*study.ARMS, "minimal", "direct", "oracle"):
        by_goal = {
            g: mean(r["scores"][arm] for r in rows if r["goal"] == g)
            for g in study.NAMES
        }
        stats = dict(utility=mean(by_goal.values()), by_goal=by_goal)
        if arm in rows[0]["actions"]:
            groups = [r["actions"][arm] for r in rows]
            stats.update(
                stable=sum(None not in g and len(set(g)) == 1 for g in groups),
                invalid=sum(g.count(None) for g in groups),
                swap=paired(
                    [(a, b) for a, b in pairs if a["truth"] != b["truth"]], arm
                ),
                decline=paired(
                    [(a, b) for a, b in pairs if a["truth"] == b["truth"]], arm
                ),
                matrix={
                    k: dict(
                        Counter(
                            a if a else "invalid"
                            for r in rows
                            if r["truth"] == k
                            for a in r["actions"][arm]
                        )
                    )
                    for k in study.ACTIONS
                },
            )
        report[arm] = stats
    return report


def usage(root):
    groups = {}
    for phase, count in (("learn", 68), ("transfer", 800)):
        rows = list(
            map(json.loads, (root / (phase + ".jsonl")).read_text().splitlines())
        )
        if len(rows) != count or len({r["key"] for r in rows}) != count:
            raise ValueError("unexpected request count")
        if any(r["input_tokens"] + r["output_tokens"] >= 2048 for r in rows):
            raise ValueError("context budget")
        groups[phase] = dict(
            calls=count,
            max_input=max(r["input_tokens"] for r in rows),
            input_tokens=sum(r["input_tokens"] for r in rows),
            output_tokens=sum(r["output_tokens"] for r in rows),
        )
        if phase == "learn":
            groups["notes"] = {
                k: note_stats([r for r in rows if r["key"].split("/")[2] == k])
                for k in ("true", "shuffled", "hidden")
            }
    return groups


if __name__ == "__main__":
    root = Path(sys.argv[1])
    data = json.loads((root / "transfer.json").read_text())
    report = audit(data)
    report["usage"] = usage(root)
    print(json.dumps(report, indent=2, sort_keys=True, ensure_ascii=False))
