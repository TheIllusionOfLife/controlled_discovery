"""A peer picks the second measurement after the first missed."""

from itertools import permutations
from statistics import mean
from relay import LABELS, FIELDS, main, seed_for
from relay_content import field, options, learn_msg
from relay_check import feedback


def design():
    for code in permutations(LABELS):
        for first in range(3):
            yield first, "".join(code)


def survivors(first, second, truth):
    return [
        i
        for i in range(3)
        if all((i == p) == (truth == p) for p in (first, second) if p is not None)
    ]


def schedule(batch, first):
    donor = (first + 1) % 3
    return dict(live=batch[first], replay=batch[donor], fixed=donor)


def run(s):
    plans = []
    for b, (first, code) in enumerate(design()):
        msg = f"A colleague checked {FIELDS[first]} and found noise. Exactly one field is reliable. Pick a DIFFERENT field for a decisive second check.\n{options(code)}\nReturn only its code A, B or C."
        plans.append(
            field(code, s.query("26b", f"plan/{b}", msg, seed=seed_for("team", b)))
        )
    rows = []
    for b, (first, code) in enumerate(design()):
        methods = schedule(plans[b - first : b - first + 3], first)
        for truth in range(3):
            if first == truth:
                continue
            cache = {}
            for arm, p in methods.items():
                evidence = (
                    feedback(first, truth)
                    + "\n"
                    + (feedback(p, truth) if p is not None else "No second check.")
                )
                if p not in cache:
                    msg = learn_msg(
                        code,
                        "Exactly one field is reliable. All checks are accurate.\n"
                        + evidence,
                    )
                    cache[p] = field(
                        code,
                        s.query(
                            "26b",
                            f"read/{b}/{truth}/{p}",
                            msg,
                            seed=seed_for("read", b, truth),
                        ),
                    )
                possible = survivors(first, p, truth)
                rows.append(
                    dict(
                        b=b,
                        first=first,
                        truth=truth,
                        arm=arm,
                        probe=p,
                        choice=cache[p],
                        pool=0.5 + 0.5 / len(possible),
                        negative=p != truth and len(possible) == 1,
                    )
                )
    summary = {}
    for arm in methods:
        subset = [r for r in rows if r["arm"] == arm]
        neg = [r for r in subset if r["negative"]]
        hits = sum(r["choice"] == r["truth"] for r in subset)
        summary[arm] = dict(
            decisive=sum(r["pool"] == 1 for r in subset) // 2,
            pooled=mean(r["pool"] for r in subset),
            hits=hits,
            model=0.5 + hits / 72,
            negative=[sum(r["choice"] == r["truth"] for r in neg), len(neg)],
        )
    return dict(summary=summary, plans=plans, rows=rows)


if __name__ == "__main__":
    main(run)
