"""Post-study audit of exact fits, without pruning candidates or changing decisions."""

import json

from aggregate import (
    BLOCKS,
    REDUCE,
    function,
    partition,
    predict,
    space,
    table,
    training,
)
from discovery import PROBES, practice, reward
from longitudinal import course


def survivors(candidates, data):
    counts = []
    for rows, label in data:
        groups = {}
        exact = []
        for p in candidates:
            key = p.field, p.keys
            if key not in groups:
                groups[key] = partition(rows, *key)
            f = function(p.formula)
            if REDUCE[p.fold](f(x, y) for x, y in groups[key]) == label:
                exact.append(p)
        candidates = exact
        counts.append(len(exact))
    return counts, candidates


def distinguish(b, candidates):
    for family, cycle in course(b)[:4]:
        index = 2 * cycle + 1
        laws = practice(b, family, index).laws
        for k in PROBES:
            rows = table(b, laws, k)
            values = [predict(rows, p) for p in candidates]
            if len(set(values)) > 1:
                return dict(
                    family=family,
                    index=index,
                    probe=k,
                    predictions=values,
                    observed=reward(laws, k),
                )
    return None


def audit():
    rows = []
    for b in BLOCKS:
        counts, left = survivors(space(), training(b)[0])
        if not left:
            raise ValueError("no exact program")
        rows.append(
            dict(
                block=b,
                counts=counts,
                programs=left,
                diagnostic=distinguish(b, left) if len(left) > 1 else None,
            )
        )
    unique = [
        sum(n == 1 for n in prefix)
        for prefix in zip(*(r["counts"] for r in rows), strict=True)
    ]
    return dict(unique=unique, rows=rows)


if __name__ == "__main__":
    print(json.dumps(audit(), indent=2))
