"""Rebuild the first passing pairs by set equality and rescore test instruments."""

import json
import sys
from collections import Counter
from functools import cache
from itertools import product
from pathlib import Path
from statistics import mean

import induction
import revision
from matching_audit import usage
from selection_audit import score

ARMS = ("initial", *revision.ARMS)
COVER = {
    p: set(product(*(range(2) if c == "*" else (int(c),) for c in p)))
    for p in revision.PATTERNS
}


def action(rule, bits):
    hits = [k for k, p in (rule or {}).items() if bits in COVER[p]]
    return hits[0] if len(hits) == 1 else "自力"


def fitting(f, w):
    train, _ = induction.split(f)
    world = induction.WORLDS[w]
    options = []
    for label in revision.TOOLS:
        target = {b for b in train if induction.truth(world, b) == label}
        options.append(
            [p for p, cases in COVER.items() if cases.intersection(train) == target]
        )
    return [dict(zip(revision.TOOLS, pair, strict=True)) for pair in product(*options)]


def simplify(saved, fits):
    """Post hoc only. Drop constraints while preserving the six outcomes."""
    if not saved:
        return None
    broader = [
        rule
        for rule in fits
        if all(COVER[saved[k]] <= COVER[rule[k]] for k in revision.TOOLS)
    ]
    shortest = max(sum(p.count("*") for p in rule.values()) for rule in broader)
    best = [
        rule for rule in broader if sum(p.count("*") for p in rule.values()) == shortest
    ]
    if len(best) != 1:
        raise ValueError("ambiguous simplification")
    return best[0]


@cache
def utilities(index, direct):
    o, t, p = induction.CASES[index]
    goal = (("predict", "one")[t], ("separate", "within")[p])[o]
    probes, targets = induction.observations(index + 8)
    values = {g: [score(x, targets, g) for x in probes] for g in induction.NAMES}
    v = values[goal]
    return {g: v[a.index(max(a))] for g, a in values.items()} | {
        "自力": mean(v) if direct is None else v[direct]
    }


def audit(events, archive, result):
    calls = {e["key"]: revision.parse(e["response"], e["reason"]) for e in events}
    if len(calls) != len(events) or len(events) != 224:
        raise ValueError("wrong call grid")
    rows = {(r["world"], r["index"]): r for r in result["rows"]}
    if len(rows) != 64 or len(result["rows"]) != 64:
        raise ValueError("wrong transfer grid")
    reference = Path(__file__).parent / "evidence/induction34/transfer.json"
    direct = {
        (r["world"], r["index"]): r["direct"]
        for r in json.loads(reference.read_text())["rows"]
    }
    sizes = Counter()
    uniform = []
    stats = {
        a: dict(
            stored=0,
            correct_on_stored=0,
            raw_fits=[0] * 3,
            raw_correct=[0] * 3,
            first_pass=[0] * 3,
            lost_by_last=0,
        )
        for a in revision.ARMS
    }
    stats["initial"] = dict(stored=0, correct_on_stored=0)
    for data in stats.values():
        data.update(
            simplified_correct=0, tool_misses=dict(no_rule=0, exact_triple=0, other=0)
        )
    for f, w in revision.HISTORIES:
        key = f"{f}/{w}"
        fits = fitting(f, w)
        sizes[len(fits)] += 1
        test = induction.split(f)[1]
        truth = [induction.truth(induction.WORLDS[w], b) for b in test]

        def correct(rule):
            return sum(action(rule, b) == y for b, y in zip(test, truth, strict=True))

        uniform.append(mean(correct(rule) / 2 for rule in fits))
        initial = calls[f"revision35/{key}/initial/0"]
        for arm in ARMS:
            raw = [initial]
            data = stats[arm]
            if arm != "initial":
                raw.extend(calls[f"revision35/{key}/{arm}/{i}"] for i in (1, 2))
                for i, rule in enumerate(raw):
                    data["raw_fits"][i] += rule in fits
                    data["raw_correct"][i] += correct(rule)
            saved = next((r for r in raw if r in fits), None)
            if saved != archive["rules"][key][arm]:
                raise ValueError("wrong first fit")
            data["simplified_correct"] += correct(simplify(saved, fits))
            if saved:
                data["stored"] += 1
                data["correct_on_stored"] += correct(saved)
                if arm != "initial":
                    data["first_pass"][raw.index(saved)] += 1
                    data["lost_by_last"] += raw[-1] not in fits
            for b, y in zip(test, truth, strict=True):
                r = rows[w, induction.CASES.index(b)]
                if (r["fold"], r["truth"], r["actions"][arm]) != (
                    f,
                    y,
                    action(saved, b),
                ):
                    raise ValueError("wrong transfer")
                if y in revision.TOOLS and action(saved, b) != y:
                    if saved is None:
                        reason = "no_rule"
                    elif "*" not in saved[y]:
                        reason = "exact_triple"
                    else:
                        reason = "other"
                    data["tool_misses"][reason] += 1
    for arm in (*ARMS, "direct", "minimal"):
        wins = set()
        scores = []
        for (w, i), row in rows.items():
            a = row["actions"][arm]
            if (arm == "direct" and a != "自力") or (
                arm == "minimal" and a != row["truth"]
            ):
                raise ValueError("wrong reference")
            if a == row["truth"]:
                wins.add((w, i))
            tools = dict(zip(revision.TOOLS, induction.WORLDS[w], strict=True))
            scores.append(utilities(i, direct[w, i])[tools.get(a, a)])
        counts = Counter(w for w, _ in wins)
        if result["summary"][arm] != dict(
            correct_by_world=[counts[w] for w in range(8)], accuracy=len(wins) / 64
        ):
            raise ValueError("wrong correct count")
        stats.setdefault(arm, {}).update(
            correct_by_action={
                a: sum(rows[k]["truth"] == a for k in wins) for a in induction.ACTIONS
            },
            swap_correct=sum(
                w % 2 == 0 and (w + 1, i) in wins and rows[w, i]["truth"] != "自力"
                for w, i in wins
            ),
            utility=mean(scores),
        )
    for other in ("count", "review", "initial"):
        delta = Counter()
        for (w, _), r in rows.items():
            a = r["actions"]
            delta[w] += (a["errors"] == r["truth"]) - (a[other] == r["truth"])

        def better(a, b):
            return sum(
                r["actions"][a] == r["truth"] != r["actions"][b] for r in rows.values()
            )

        stats["vs_" + other] = dict(
            wins=better("errors", other),
            losses=better(other, "errors"),
            world_wins=sum(x > 0 for x in delta.values()),
        )
    passed = all(
        d["world_wins"] >= 6 and (d["wins"] - d["losses"]) / 64 >= 0.1
        for d in (stats["vs_review"], stats["vs_count"])
    )
    if passed != result["summary"]["advance"]:
        raise ValueError("wrong decision")
    return dict(
        **stats,
        fits=dict(sizes),
        uniform=mean(uniform),
        invalid=list(calls.values()).count(None),
    )


if __name__ == "__main__":
    root = Path(sys.argv[1])
    log = root / "learn.jsonl"
    events = [json.loads(line) for line in log.read_text().splitlines()]
    report = audit(
        events,
        json.loads((root / "learn.json").read_text()),
        json.loads((root / "transfer.json").read_text()),
    )
    report.update(
        usage=usage(log),
        max_tokens=max(r["input_tokens"] + r["output_tokens"] for r in events),
        truncated=sum(r["reason"] == "length" for r in events),
    )
    print(json.dumps(report, indent=2, sort_keys=True, ensure_ascii=False))
