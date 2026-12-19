"""Follow an inferred field through claim-only transfer and private review."""

from statistics import mean
from relay import FIELDS, main, seed_for
from relay_content import records, field, learn_msg, contrast, deploy


def claim(f):
    return "No field transmitted." if f is None else f"Proposed field: {FIELDS[f]}."


def summarize(rows):
    scores = {
        a: [1 if r[a] == r["rule"] % 3 else 0.5 for r in rows]
        for a in ("copy", "review", "sender")
    }
    out = {}
    for a, v in scores.items():
        out[a] = dict(
            hits=v.count(1),
            accuracy=mean(v),
            against_review=contrast(v, scores["review"]),
            inherited_wrong=sum(
                r[a] == r["sender"] and r[a] is not None and r[a] != r["rule"] % 3
                for r in rows
            ),
            repairs=sum(x > y for x, y in zip(v, scores["sender"], strict=True)),
            losses=sum(x < y for x, y in zip(v, scores["sender"], strict=True)),
        )
    return out


def run(s):
    rows = []
    costs = {a: [0, 0] for a in ("copy", "review", "sender")}
    for b in range(100, 118):
        k, code, arms = records(b)

        def infer(a, key, record):
            before = s.cost
            choice = s.query(
                "26b",
                f"{b}/{a}",
                learn_msg(key, record),
                seed=seed_for("sender", b, int(a != "sender")),
            )
            costs[a] = [
                x + y - z for x, y, z in zip(costs[a], s.cost, before, strict=True)
            ]
            return field(key, choice)

        f = infer("sender", code, arms["private"])
        next_code = code[1:] + code[:1]
        msg = claim(f)
        rows.append(
            dict(
                block=b,
                rule=k,
                sender=f,
                copy=infer("copy", next_code, msg),
                review=infer("review", next_code, arms["private"] + "\n" + msg),
            )
        )
    out = summarize(rows)
    for arm in out:
        if (
            mean(mean(deploy(r["block"], r["rule"], r[arm])) for r in rows)
            != out[arm]["accuracy"]
        ):
            raise ValueError("deployment score mismatch")
    return dict(summary=out, tokens_by_stage=costs, histories=rows)


if __name__ == "__main__":
    main(run)
