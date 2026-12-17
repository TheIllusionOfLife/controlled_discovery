"""Audit method transfer, label rotations and bounded expression semantics."""

import json
import sys
from pathlib import Path
from statistics import mean

from coaching_audit import best_counts
from execution import LAYOUTS, MODES, calculate, python_scores
from human_pilot import menu_for


def exact(text, layout):
    """Stronger than matching rankings. Require exact hits on every count tuple."""
    if not text:
        return False
    for n in (8, 12):
        for a in range(n + 1):
            for b in range(n + 1 - a):
                for c in range(n + 1 - a - b):
                    d = n - a - b - c
                    try:
                        found = calculate(
                            text, dict(zip(layout, (a, b, c, d), strict=True))
                        )
                    except ValueError:
                        return False
                    if found != max(a, b) + max(c, d):
                        return False
    return True


def gate(means):
    def passes(arm):
        return means["live3"] - means[arm] >= 0.02

    win = all(passes(a) for a in ("initial", "private3"))
    if "blank" in means:
        win = win and passes("blank")
    return dict(coaching=win, accumulation=win and passes("reset"))


def diagnostics(cases, arm):
    rows = [c["arms"][arm] for c in cases]
    result = {}
    for mode in ("free", "enum"):
        paired = (
            [r for r in rows if r[mode]["valid"] and r[mode + "_rotated"]["valid"]]
            if mode + "_rotated" in rows[0]
            else []
        )
        result[mode] = dict(
            paired=len(paired),
            rotation_matches=sum(
                r[mode]["index"] == r[mode + "_rotated"]["index"] for r in paired
            ),
        )
    both = [r for r in rows if r["enum"]["valid"] and r["free"]["valid"]]
    result["direct"] = dict(
        paired=len(both),
        changed=sum(r["enum"]["index"] != r["free"]["index"] for r in both),
        free_minus_enum=mean(r["free"]["score"] - r["enum"]["score"] for r in both)
        if both
        else None,
    )
    tables = [
        (r["table"], c["actual"])
        for r, c in zip(rows, cases, strict=True)
        if r["table"]["counts"] is not None
    ]
    result["table"] = dict(
        complete=len(tables),
        exact_cells=sum(
            x == y
            for t, truth in tables
            for x, y in zip(t["counts"], truth, strict=True)
        ),
        selections=sum(t["valid"] for t, _ in tables),
        consistent=sum(
            t["counts"][t["index"]] == max(t["counts"]) for t, _ in tables if t["valid"]
        ),
    )
    return result


def last_line(data):
    result = {}
    cases = data["cases"]
    for name, outputs in data["rules"].items():
        rules = [
            t.strip().splitlines()[-1].strip() if t and t.strip() else None
            for t in outputs
        ]
        stats = []
        for i, c in enumerate(cases):
            n, k = (8, 1) if i < len(cases) // 2 else (12, 2)
            menu = menu_for(c["key"], n, k)
            scores = [x / (n * k) for x in best_counts(menu)]
            stats.append(python_scores(menu, rules, scores))
        result[name] = dict(
            valid=sum(x["valid"] for x in stats),
            accuracy=mean(x["score"] for x in stats),
            optimal=mean(x["optimal"] for x in stats),
            exact_rules=[
                layout
                for layout, t in zip(LAYOUTS, rules, strict=True)
                if exact(t, layout)
            ],
        )
    return result


def audit(data):
    cases = data["cases"]
    for i, c in enumerate(cases):
        key = f"{data['stream']}/test/{i}"
        n, k = (8, 1) if i < len(cases) // 2 else (12, 2)
        counts = best_counts(menu_for(key, n, k))
        if key != c["key"] or c["actual"] != counts:
            raise ValueError("incorrect menu or score")
        for results in c["arms"].values():
            for mode, row in results.items():
                if mode != "python":
                    expected = (
                        counts[row["index"]] / (n * k)
                        if row["valid"]
                        else mean(counts) / (n * k)
                    )
                    if abs(row["score"] - expected) > 1e-12:
                        raise ValueError("choice score mismatch")
    gates = {}
    if "initial" in data["methods"]:
        for mode in MODES:
            gates[mode] = gate(
                {
                    arm: r[mode]["accuracy"]
                    for arm, r in data["summary"].items()
                    if mode in r
                }
            )
    return dict(
        gates=gates,
        last_line=last_line(data),
        uniform=mean(c["uniform"] for c in cases),
        optimal=mean(c["optimal"] for c in cases),
        methods={a: diagnostics(cases, a) for a in data["methods"]},
        exact_rules={
            a: [
                layout
                for layout, text in zip(LAYOUTS, rules, strict=True)
                if exact(text, layout)
            ]
            for a, rules in data["rules"].items()
        },
    )


if __name__ == "__main__":
    print(json.dumps(audit(json.loads(Path(sys.argv[1]).read_text())), indent=2))
