"""Show attribute rankings but keep the relevant attribute hidden."""

from random import Random
from relay import RULES, LABELS, best, calibration, main, seed_for


def pool(k):
    start = k // 3 * 3
    return range(start, start + 3)


def ranks(t, k):
    return "\n".join(f"{RULES[j]} = {best(t, j)}" for j in pool(k))


def panels(stream, k):
    rng = Random(f"{stream}/{k}")
    rows = []
    for a in rng.sample(LABELS, 3):
        while True:
            t = list(map(list, zip(*(rng.sample(range(10, 100), 3) for _ in range(3)))))
            if best(t, k) == a and len({best(t, i) for i in pool(k)}) == 3:
                rows.append(t)
                break
    return rows


def prompt(t, k, note):
    return f"One sensor predicts the hidden bit perfectly. Others are noise.\nSelection rule: {note}\nSensor lookup:\n{ranks(t, k)}\nSelect the perfect sensor. Return only its letter A, B or C."


def run(s):
    results = {}
    for arm in ["same", "new", "blind"]:
        tests = (
            list(calibration())
            if arm == "same"
            else [(k, t) for k in range(6) for t in panels("screen", k)]
        )
        hits = invalid = 0
        for i, (k, t) in enumerate(tests):
            note = "unknown" if arm == "blind" else RULES[k]
            choice = s.query(
                "26b", f"{arm}/{i}", prompt(t, k, note), seed=seed_for("relay", i)
            )
            hits += choice == best(t, k)
            invalid += choice is None
        results[arm] = dict(hits=hits, invalid=invalid, accuracy=0.5 + hits / 36)
    return results


if __name__ == "__main__":
    main(run)
