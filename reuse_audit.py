"""Report by-history contrasts. Raw line checks never write to the library."""

import json
import sys
from pathlib import Path
from statistics import mean

from reuse import ARMS, GOALS, LAYOUTS, verified


def contains_rule(text, layout):
    return any(verified(line.strip(), layout) for line in text.splitlines())


def paired(rows, control):
    def delta(r):
        other = r["direct"] if control == "direct" else r["arms"][control]["score"]
        return r["arms"]["live"]["score"] - other

    differences = [
        mean(delta(r) for r in rows if r["layout"] == k)
        for k in sorted({r["layout"] for r in rows})
    ]
    return dict(
        win=sum(x > 1e-12 for x in differences),
        tie=sum(abs(x) <= 1e-12 for x in differences),
        loss=sum(x < -1e-12 for x in differences),
    )


def acquisition(root):
    passed = json.loads((root / "train.json").read_text())["passed"]
    log = [
        r
        for r in map(json.loads, (root / "train.jsonl").read_text().splitlines())
        if "key" in r
    ]
    totals = {}
    for group in ("draft", "question", *ARMS):
        rows = [r for r in log if group in r["key"].split("/")]
        stats = dict(
            calls=len(rows),
            input_tokens=sum(r["input_tokens"] for r in rows),
            output_tokens=sum(r["output_tokens"] for r in rows),
            truncated=sum(r["reason"] == "length" for r in rows),
        )
        if group in ARMS:
            flags = [passed[k][group] for k in LAYOUTS]
            stats.update(
                passes=[sum(stage) for stage in zip(*flags, strict=True)],
                retained=sum(map(any, flags)),
                recovered=sum(not x[0] and any(x[1:]) for x in flags),
            )
        if group != "question":
            found = set()
            for row in log:
                _, layout, stage, *_ = row["key"].split("/")
                if stage in (group, "draft") and contains_rule(row["response"], layout):
                    found.add(layout)
            stats["raw_any_line_histories"] = sorted(found)
        totals[group] = stats
    return totals


def transfer(root):
    cases = json.loads((root / "deploy.json").read_text())["cases"]
    output = {}
    for goal in GOALS:
        rows = [r for r in cases if r["goal"] == goal]
        stats = dict(
            paired={a: paired(rows, a) for a in ("direct", "private", "static")},
            invalid_direct=sum(r["choice"] is None for r in rows),
        )
        for a in ARMS:
            active = [r for r in rows if r["arms"][a]["tool"] is not None]
            stats[a] = dict(
                invalid=sum(u is None for r in rows for u in r["arms"][a]["use"]),
                uses_by_position=[
                    sum(r["arms"][a]["use"][i] is True for r in active)
                    for i in range(2)
                ],
                tool_optimal=sum(
                    r["scores"][r["arms"][a]["tool"]] == max(r["scores"])
                    for r in active
                ),
            )
        output[goal] = stats
    return output


if __name__ == "__main__":
    root = Path(sys.argv[1])
    print(
        json.dumps(
            dict(training=acquisition(root), transfer=transfer(root)),
            indent=2,
            sort_keys=True,
        )
    )
