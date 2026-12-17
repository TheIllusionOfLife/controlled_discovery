"""Offline checks and exploratory readout swaps for the delayed study."""

import json
from itertools import product
from math import isclose
from pathlib import Path
from statistics import mean

from active import OPS, matrix, outcomes, panel
from delayed import METHODS, PAIRS


def follow(tree, grid, truth, scores, flips, hard):
    """Walk by error locations. Track excess loss in units of log(9)."""
    losses = dict.fromkeys(range(len(grid)), 0)
    prefix = ""
    seen = set()
    for flip in flips:
        i = tree[prefix]["query"]
        if i in seen or not 0 <= i < len(truth):
            raise ValueError("invalid path")
        seen.add(i)
        bit = truth[i] ^ flip
        prefix += str(bit)
        losses = {k: n + (grid[k][i] != bit) for k, n in losses.items()}
        best = min(losses.values())
        losses = {k: n for k, n in losses.items() if n <= best + int(not hard)}
    return scores[min(losses, key=losses.get)]


def check(b, record, op):
    pool, held = panel(b, False), panel(b, True)
    grid = matrix(record["forms"], pool)
    truth = outcomes(b, pool, op)
    labels = outcomes(b, held, op)
    predictions = matrix(record["forms"], held)
    scores = [
        sum(x == y for x, y in zip(row, labels, strict=True)) / len(labels)
        for row in predictions
    ]
    exact = [
        row == truth and score == 1 for row, score in zip(grid, scores, strict=True)
    ]
    result = dict(full=any(exact), short=any(exact[:3]))
    law = record["laws"][op]
    for arm in ("five", "hard", "three", *METHODS):
        tree = record["trees"][arm]
        g = grid[:3] if arm == "three" else grid
        for hard in (False, True) if arm in ("five", "hard") else (False,):
            by_mask = {
                mask: follow(tree, g, truth, scores, mask, hard)
                for mask in product((0, 1), repeat=3)
            }
            total = sum(
                s * 0.1 ** sum(m) * 0.9 ** (3 - sum(m)) for m, s in by_mask.items()
            )
            if hard == (arm == "hard"):
                if not isclose(total, law["noisy"][arm]) or not isclose(
                    by_mask[0, 0, 0], law["clean"][arm]
                ):
                    raise ValueError(f"inconsistent {b} {op} {arm}")
                result[arm] = total
                result[arm + "_first_error_only"] = by_mask[1, 0, 0]
            else:
                result[arm + "_swapped_readout"] = total
    return result


def audit(report):
    rows = []
    pairs = []
    for b, s in PAIRS.items():
        record = report["targets"][str(b)]
        if record["source"] != s:
            raise ValueError("mismatched source")
        rows.extend(check(b, record, op) for op in OPS)
        feedback = report["sources"][str(s)]["noisy"]
        shown = {k: round(v, 6) for k, v in feedback.items()}
        top = [k for k in METHODS if shown[k] == max(shown.values())]
        choice = record["choices"]
        scores = record["noisy"]
        pairs.append(
            dict(
                changed_blind=choice["memory"] != choice["blind"],
                changed_rotated=choice["memory"] != choice["rotated"],
                picked_source_best=choice["memory"] in top,
                source_best=mean(scores[k] for k in top),
                target_ceiling=max(scores[k] for k in METHODS),
            )
        )
    return dict(
        exact_counts={k: sum(r[k] for r in rows) for k in ("short", "full")},
        means={
            k: mean(r[k] for r in rows) for k in rows[0] if k not in ("short", "full")
        },
        counts={
            k: sum(p[k] for p in pairs)
            for k in ("changed_blind", "changed_rotated", "picked_source_best")
        },
        policies={
            k: mean(p[k] for p in pairs) for k in ("source_best", "target_ceiling")
        },
    )


if __name__ == "__main__":
    print(
        json.dumps(
            audit(json.loads(Path("evidence/delayed26.json").read_text())), indent=2
        )
    )
