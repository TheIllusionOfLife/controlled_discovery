"""Paired action contrasts and per-history transfer diagnostics for study 29."""

import json
import sys
from pathlib import Path

from applicability import summarize
from reuse import GOALS


def changes(rows, factor):
    mode, pairs = {
        "label": ("letters", [(0, 2), (1, 3)]),
        "position": ("letters", [(0, 1), (2, 3)]),
        "word_order": ("words", [(0, 1)]),
    }[factor]
    valid = changed = 0
    for row in rows:
        for left, right in pairs:
            a, b = row[mode][left], row[mode][right]
            if a is not None and b is not None:
                valid += 1
                changed += a != b
    return dict(changed=changed, valid=valid)


def cues(rows):
    valid = affirmative = negative = 0
    for row in rows:
        verdict = row["fit"]["documented"]
        carried, inverted = row["carry"][0], row["invert"][0]
        if None in (verdict, carried, inverted):
            continue
        valid += 1
        affirmative += carried if verdict else inverted
        negative += inverted if verdict else carried
    return dict(valid=valid, affirmative=affirmative, negative=negative)


def use_after_fit(rows, mode):
    choices = [
        value
        for row in rows
        if row["fit"]["documented"] == (row["goal"] == "predict")
        for value in row[mode]
    ]
    return dict(uses=sum(x is True for x in choices), opportunities=len(choices))


def audit(result):
    rows = result["rows"]
    purpose = {}
    for control, name in [(False, "learned"), (True, "control")]:
        part = [p for p in result["purposes"] if p["control"] == control]
        purpose[name] = dict(
            correct=sum(p["correct"] for p in part),
            invalid=sum(p["value"] is None for p in part),
        )
    goals = {}
    modes = ("letters", "words", "carry", "invert")
    for goal in GOALS:
        part = [r for r in rows if r["goal"] == goal]
        goals[goal] = dict(
            flips={k: changes(part, k) for k in ("label", "position", "word_order")},
            after_correct_fit={m: use_after_fit(part, m) for m in modes},
            cues=cues(part),
            invalid_actions=sum(u is None for r in part for m in modes for u in r[m]),
            invalid_direct=sum(r["direct"] is None for r in part),
            optimal_direct=sum(r["scores"]["direct"] == r["optimal"] for r in part),
            correct_on_both_formulas=sum(
                r["fit"]["code"] == (goal == "predict")
                and r["fit"]["control"] == (goal == "separate")
                for r in part
            ),
        )
    return dict(
        purpose=purpose,
        goals=goals,
        histories={
            k: summarize([r for r in rows if r["layout"] == k])
            for k in sorted({r["layout"] for r in rows})
        },
    )


if __name__ == "__main__":
    print(
        json.dumps(
            audit(json.loads(Path(sys.argv[1]).read_text())), indent=2, sort_keys=True
        )
    )
