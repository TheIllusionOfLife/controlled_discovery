"""Exhaust two-reader schedules, querying each distinct local policy input once."""

from itertools import permutations, product
from statistics import mean
from relay import LABELS, main
from relay_content import options, field
from relay_generations import archive, remaining


def allocate(arm, events):
    if arm == "early":
        return [events, []]
    if arm == "spread":
        return [[events[0]], [events[1]]]
    if arm == "independent":
        return [[], []]
    raise ValueError("unknown schedule")


def design():
    maps = ["".join(c) for c in permutations(LABELS)]
    return product(range(3), range(3), range(3), maps, maps)


def ambiguous(truth, p, q):
    return p == q and p != truth


def measure(truth, history, plans):
    probes = history + [p for p in plans if p is not None]
    failed = [p for p in probes if p != truth]
    feasible = remaining([(p, p == truth) for p in probes])
    return (
        0.5 + 0.5 / len(feasible),
        len(probes) - len(set(probes)),
        len(failed) - len(set(failed)),
    )


def request(packet, code):
    history = archive("raw", packet, None)
    return f"Exactly one field is reliable. Previous checks are exact.\nChecks received: {history}\nChoose one new check to identify the reliable field. Avoid redundant checks where possible.\n{options(code)}\nReturn only the field code A, B or C."


def evaluate(lookup, arm):
    scores = []
    for truth, p, q, c, d in design():
        events = [(p, p == truth), (q, q == truth)]
        packets = allocate(arm, events)
        plans = [
            lookup(request(batch, code))
            for batch, code in zip(packets, (c, d), strict=True)
        ]
        acc, duplicates, failed = measure(truth, [p, q], plans)
        scores.append(
            (
                acc,
                duplicates,
                failed,
                ambiguous(truth, p, q),
                plans[0] is not None and plans[0] == plans[1],
                plans.count(None),
            )
        )
    a, dup, fail, uncertain, same, invalid = zip(*scores, strict=True)
    return dict(
        accuracy=mean(a),
        ambiguous_accuracy=mean(x for x, u in zip(a, uncertain, strict=True) if u),
        unresolved=a.count(0.75),
        mean_duplicates=mean(dup),
        mean_repeat_failures=mean(fail),
        same_plan=sum(same),
        invalid=sum(invalid),
    )


def run(s):
    cache = {}

    def lookup(msg):
        return cache[msg]

    schedules = ("independent", "early", "spread")
    for truth, p, q, c, d in design():
        events = [(p, p == truth), (q, q == truth)]
        for arm in schedules:
            for packet, code in zip(allocate(arm, events), (c, d), strict=True):
                msg = request(packet, code)
                if msg not in cache:
                    cache[msg] = field(
                        code, s.query("26b", f"timing/{len(cache)}", msg, seed=805)
                    )
    return dict(
        summary={a: evaluate(lookup, a) for a in schedules},
        before=1 - 1 / 18,
        uniform_random=1 - 1 / 162,
        fixed_distinct=1,
    )


if __name__ == "__main__":
    main(run)
