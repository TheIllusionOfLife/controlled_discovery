"""Test advice under one perfectly reliable yes/no calibration."""

from random import Random
from statistics import mean
from relay import FIELDS, LABELS, seed_for, main
from relay_content import contrast, field, learn_msg
from relay_sender import claim


def block(b):
    rng = Random(f"check/{b}")
    truth = rng.randrange(3)
    blind = rng.randrange(3)
    return (
        truth,
        (truth, (truth + rng.choice([1, 2])) % 3),
        blind,
        "".join(rng.sample(LABELS, 3)),
    )


def feedback(probe, truth):
    return f"Check of {FIELDS[probe]}: " + ("reliable." if probe == truth else "noise.")


def ceiling(proposal, probe):
    return sum(
        max(0.5 if i == proposal else 0.25 for i in range(3) if (i == probe) == outcome)
        for outcome in [True, False]
    )


def run(s):
    rows = []
    for b in range(12):
        truth, claims, blind, code = block(b)
        for i, proposal in enumerate(claims):
            row = dict(block=b, truth=truth, proposal=proposal, blind=blind)
            for arm, probe in dict(target=proposal, random=blind, hidden=None).items():
                info = "Check withheld." if probe is None else feedback(probe, truth)
                msg = learn_msg(
                    code,
                    claim(proposal)
                    + "\nProposals are right half the time. A check is always accurate. Keep the reliable field, never noise.\n"
                    + info,
                )
                row[arm] = field(
                    code,
                    s.query("26b", f"{b}/{i}/{arm}", msg, seed=seed_for("check", b)),
                )
            rows.append(row)
    scores = {}
    summary = {}
    for a in ("target", "random", "hidden"):
        hits = [r[a] == r["truth"] for r in rows]
        scores[a] = [0.5 + 0.25 * sum(hits[i : i + 2]) for i in range(0, len(hits), 2)]
        summary[a] = dict(
            accuracy=mean(scores[a]), repairs=sum(hits[1::2]), lost=12 - sum(hits[::2])
        )
    return dict(
        summary=summary,
        target_minus={
            a: contrast(scores["target"], scores[a]) for a in ("random", "hidden")
        },
        coincidences=sum(r["proposal"] == r["blind"] for r in rows),
        rows=rows,
    )


if __name__ == "__main__":
    main(run)
