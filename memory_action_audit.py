"""Reconstruct choices and updates from the displayed options in both studies."""

import json
import sys
from collections import Counter, defaultdict
from itertools import product
from math import isclose
from pathlib import Path
from statistics import mean

import deferral
from deferral_audit import display, evidence

LABELS = {"Xのみ": "X", "Yのみ": "Y", "両方": "XY"}


def read(path):
    return [json.loads(line) for line in path.read_text().splitlines()]


def previous_events():
    return {
        e["key"]: e
        for e in read(Path(__file__).parent / "evidence/defer38/learn.jsonl")
    }


def decode(events):
    old = previous_events()
    prior = {
        (i, j): LABELS[display(old[f"defer38/joint/{i}/{j}"])[1]]
        for i, j in product(range(24), range(9))
    }
    actions = {}
    updates = {}
    checks = defaultdict(lambda: dict(correct=0, total=0))
    repeat = invalid = 0
    for e in events:
        _, mode, index, *args = e["key"].split("/")
        i = int(index)
        _, answer = display(e)
        invalid += answer is None
        msg = e["body"]["messages"][0]["content"]
        valid = evidence(e)
        if mode == "act":
            note, s, r = args
            if note == "none":
                prev = old[f"defer38/optional/{i}/{s}/{r}"]
                if prev["body"] != e["body"]:
                    raise ValueError("changed baseline")
                repeat += display(prev)[1] == answer
            outcome = None
            if answer == "終了":
                outcome = "stop"
            elif answer:
                order = deferral.ORDERS[deferral.STATES[i][1]]
                outcome = dict(zip(order, answer.split(), strict=True))
            actions[i, note, int(s), int(r)] = outcome
        else:
            case, r = args
            lines = msg.split("追加観察\n")[1].splitlines()
            obs = lines[2].split()[1]
            predictions = {line[0]: line.split()[1] for line in lines[:2]}
            target = "".join(k for k in valid if predictions[k] == obs)
            if not target:
                raise ValueError("impossible outcome")
            chosen = LABELS.get(answer)
            kind = (
                "informative" if predictions["X"] != predictions["Y"] else "redundant"
            )
            group = checks[kind + ("_after_tie" if valid == "XY" else "_after_single")]
            group["correct"] += target == chosen
            group["total"] += 1
            updates[i, predictions["X"], predictions["Y"], obs, int(r)] = chosen
    if len(events) != 1296 or len(actions) != 960 or len(updates) != 336:
        raise ValueError("incomplete call grid")
    return (
        prior,
        actions,
        updates,
        dict(updates=dict(checks), repeat=repeat, invalid=invalid),
    )


def classify(i, action, updates):
    if not action or action == "stop":
        return action or "invalid", 0
    x, y = action["X"], action["Y"]
    if x == y:
        return "redundant", 0
    v, o, p, q, a = deferral.STATES[i]
    if p != q:
        return "probe", 0
    resolved = sum(
        updates[i, x, y, x, r] == "X" and updates[i, x, y, y, r] == "Y"
        for r in range(3)
    )
    return "probe", resolved


def program_trigger(prior, updates):
    """Post hoc. Require a probe when the stored set contains both hypotheses."""
    old = previous_events()
    counts = Counter()
    for (i, j), kept in prior.items():
        v, o, x, y, a = deferral.STATES[i]
        if x != y:
            counts["unnecessary" if kept == "XY" else "correct_stop"] += 6
            counts["right_singleton"] += 6 * (kept == ("X" if x == a else "Y"))
            continue
        if kept != "XY":
            counts["premature"] += 6
            continue
        for sign, r in product(range(2), range(3)):
            counts["asked"] += 1
            event = old[f"defer38/forced/{v}/{o}/{sign}/{r}"]
            _, answer = display(event)
            action = dict(zip(deferral.ORDERS[o], answer.split(), strict=True))
            kind, resolved = classify(i, action, updates)
            counts["informative"] += kind == "probe"
            counts["resolved"] += resolved
            ideal = {"X": deferral.WORDS[v][sign], "Y": deferral.WORDS[v][1 - sign]}
            counts["ideal_resolved"] += classify(i, ideal, updates)[1]
    return dict(counts)


def audit(events, result):
    prior, actions, updates, report = decode(events)
    report["program_trigger"] = program_trigger(prior, updates)
    counts = defaultdict(Counter)
    by_word = defaultdict(lambda: [Counter(), Counter()])
    changes = defaultdict(
        lambda: {k: dict(gains=0, losses=0) for k in ("probe", "stop")}
    )
    for i, (v, o, x, y, a) in enumerate(deferral.STATES):
        others = [
            d for d, b in enumerate(deferral.STATES) if b[:2] == (v, o) and i != d
        ]
        actual = "XY" if x == y else "X" if x == a else "Y"
        goal = "probe" if x == y else "stop"
        for j, s, r in product(range(9), range(2), range(4)):
            own = prior[i, j]
            chosen = classify(i, actions[i, own, s, r], updates)[0] == goal
            plans = dict(
                none=["none"],
                blank=["blank"],
                own=[own],
                other=[prior[d, j] for d in others],
                oracle=[actual],
                always_both=["XY"],
            )
            for policy, notes in plans.items():
                for note in notes:
                    action, resolved = classify(i, actions[i, note, s, r], updates)
                    c = counts[policy]
                    c[goal + "_total"] += 1
                    c[goal] += action == goal
                    by_word[policy][v][goal] += action == goal
                    if x == y:
                        c["premature"] += action == "stop"
                        c["redundant"] += action == "redundant"
                        c["resolved"] += resolved
                        c["strict"] += resolved * (own == "XY")
                    if policy in ("none", "blank", "other"):
                        delta = changes["vs_" + policy][goal]
                        delta["gains"] += chosen and action != goal
                        delta["losses"] += not chosen and action == goal
    balanced = {}
    for policy, c in counts.items():
        rates = {
            k: c[k] / c["probe_total"] for k in ("probe", "premature", "redundant")
        }
        rates.update(
            stop=c["stop"] / c["stop_total"],
            resolved=c["resolved"] / (3 * c["probe_total"]),
        )
        rates["balanced"] = balanced[policy] = mean([rates["probe"], rates["stop"]])
        if any(not isclose(result["summary"][policy][k], v) for k, v in rates.items()):
            raise ValueError("wrong policy rates")
    own = counts["own"]
    passed = (
        own["probe"] >= 461
        and own["stop"] >= 922
        and all(
            balanced["own"] + 1e-12 >= balanced[k] + 0.1
            for k in ("none", "blank", "other")
        )
    )
    if passed != result["advance"]:
        raise ValueError("wrong decision")
    return dict(**report, policies=dict(counts), by_word=dict(by_word), **changes)


if __name__ == "__main__":
    root = Path(sys.argv[1])
    events = read(root / "learn.jsonl")
    report = audit(events, json.loads((root / "transfer.json").read_text()))
    report.update(
        calls=len(events),
        input_tokens=sum(e["input_tokens"] for e in events),
        output_tokens=sum(e["output_tokens"] for e in events),
        max_tokens=max(e["input_tokens"] + e["output_tokens"] for e in events),
        stops=Counter(e["reason"] for e in events),
    )
    print(json.dumps(report, indent=2, sort_keys=True))
