"""Verify the repeated consultation by exhaustively enumerating binary predictors."""

import json
import sys
from itertools import product
from pathlib import Path
from statistics import mean

from human_pilot import LABELS, menu_for


def best_counts(menu):
    probes, targets = menu

    def hits(probe, truth, predictor):
        return sum(
            predictor[int(bit)] == label
            for bit, label in zip(probe, truth, strict=True)
        )

    return [
        sum(max(hits(p, t, rule) for rule in product("01", repeat=2)) for t in targets)
        for p in probes
    ]


def breakdown(rows):
    exact = impossible = all_tied = direct_max = unique = 0
    values = []
    for row in rows:
        f, actual = row["forecast"], row["actual"]
        exact += sum(x == y for x, y in zip(f, actual, strict=True))
        impossible += sum(x < row["floor"] or x > row["total"] for x in f)
        maxima = [i for i, x in enumerate(f) if x == max(f)]
        all_tied += len(maxima) == len(f)
        hit = LABELS.index(row["choice"]) in maxima
        direct_max += hit
        unique += hit and len(maxima) == 1
        values.append(mean(actual[i] for i in maxima) / row["total"])
    return dict(
        exact=exact,
        impossible=impossible,
        all_tied=all_tied,
        direct_max=direct_max,
        direct_unique_max=unique,
        tie_averaged=mean(values),
    )


def verify(record):
    cases = record["cases"]
    rows = record["audit"]["rows"]
    if len(cases) != 24 or len(rows) != 12:
        raise ValueError("incomplete panel")
    details = {arm: [] for arm in ("initial", "private3", "live3")}
    for i, c in enumerate(cases):
        n, k = (8, 1) if i < 12 else (12, 2)
        expected = f"{record['stream']}/test/{i}"
        if c["key"] != expected:
            raise ValueError("case order mismatch")
        menu = menu_for(expected, n, k)
        counts = best_counts(menu)
        for arm, choice in c["choices"].items():
            if c["scores"][arm] != counts[LABELS.index(choice)] / (n * k):
                raise ValueError("direct score mismatch")
        if i % 12 < 6:
            floor = sum(max(t.count("0"), t.count("1")) for t in menu[1])
            for arm in details:
                row = rows[6 * (i // 12) + i % 12][arm]
                if row["actual"] != counts or row["choice"] != c["choices"][arm]:
                    raise ValueError("count audit mismatch")
                details[arm].append(row | dict(floor=floor, total=n * k))

    def contrast(arm):
        ds = [c["scores"]["live3"] - c["scores"][arm] for c in cases]
        return dict(
            mean=mean(ds),
            wins=sum(d > 0 for d in ds),
            ties=ds.count(0),
            losses=sum(d < 0 for d in ds),
            changed=sum(c["choices"]["live3"] != c["choices"][arm] for c in cases),
        )

    return dict(
        paired={a: contrast(a) for a in ("initial", "private3", "live1", "reset")},
        counts={arm: breakdown(d) for arm, d in details.items()},
        uniform=mean(c["random"] for c in cases),
        optimal=mean(c["optimal"] for c in cases),
    )


if __name__ == "__main__":
    print(json.dumps(verify(json.loads(Path(sys.argv[1]).read_text())), indent=2))
