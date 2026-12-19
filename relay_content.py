"""Four matched encodings of one fully diagnostic calibration."""

from random import Random
from statistics import mean
from relay import LABELS, FIELDS, RULES, best, utility, main, seed_for
from relay_ranks import ranks, panels, pool


def records(b):
    rng = Random(f"content/{b}")
    k = rng.randrange(6)
    code = "".join(rng.sample(LABELS, 3))
    table = rng.choice(panels("practice" + str(b), k))
    winner = best(table, k)
    valid = [j for j in pool(k) if best(table, j) == winner]
    (j,) = valid
    bad = [RULES[i] for i in pool(k) if i != j]
    rng.shuffle(bad)
    return (
        k,
        code,
        dict(
            private=f"{ranks(table, k)}\nPerfect sensor = {winner}",
            success=f"Confirmed hypothesis: {RULES[j]} is perfect.",
            refuted=f"Rejected hypotheses: {bad[0]} and {bad[1]} are noise.",
            method=f"To find the perfect sensor, select the {RULES[j]}.",
        ),
    )


def options(code):
    return "\n".join(f"{a} = {FIELDS[code.index(a)]}" for a in LABELS)


def learn_msg(code, record):
    return f"Only one field determines which sensor is perfect. Keep this field for new devices even when the ranking direction changes.\nCalibration record:\n{record}\nField codes:\n{options(code)}\nWhich field should be kept? Return only its code A, B or C."


def field(code, choice):
    return code.index(choice) if choice else None


def deploy(b, k, f):
    scores = []
    for j in (k, (k + 3) % 6):
        policy = None if f is None else 3 * (j // 3) + f
        scores.append(
            mean(
                utility(None if policy is None else best(t, policy), best(t, j))
                for t in panels(f"transfer/{b}", j)
            )
        )
    return scores


def contrast(values, baseline):
    diffs = [x - y for x, y in zip(values, baseline, strict=True)]
    rng = Random("paired relay")
    samples = sorted(mean(rng.choices(diffs, k=len(diffs))) for _ in range(2000))
    return [mean(diffs), samples[50], samples[1949]]


def run(s):
    histories = []
    for b in range(18):
        k, code, arms = records(b)
        order = list(arms)
        Random(b).shuffle(order)
        chosen = {}
        for a in order:
            choice = s.query(
                "26b",
                f"{b}/{a}",
                learn_msg(code, arms[a]),
                seed=seed_for("relay-content", b),
            )
            chosen[a] = field(code, choice)
        histories.append(dict(block=b, rule=k, code=code, fields=chosen))
    scores = {
        a: [mean(deploy(h["block"], h["rule"], h["fields"][a])) for h in histories]
        for a in arms
    }
    return dict(
        summary={
            a: dict(score=mean(v), hits=v.count(1), diff=contrast(v, scores["private"]))
            for a, v in scores.items()
        },
        histories=histories,
    )


if __name__ == "__main__":
    main(run)
