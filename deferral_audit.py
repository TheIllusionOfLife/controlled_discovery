"""Rescore from printed option meanings and observed prediction strings."""

import json
import sys
from collections import Counter
from itertools import product
from pathlib import Path
from statistics import mean

import deferral as study


def display(event):
    msg = event["body"]["messages"][0]["content"]
    lines = msg.split("記号だけで回答。\n")[1].splitlines()
    options = dict(line.split(" ", 1) for line in lines)
    try:
        code = json.loads(event["response"])
    except json.JSONDecodeError:
        code = None
    answer = (
        options.get(code)
        if event["reason"] == "stop" and isinstance(code, str)
        else None
    )
    return options, answer


def evidence(event):
    lines = event["body"]["messages"][0]["content"].splitlines()
    obs = lines[3].split()[1]
    return "".join(sorted(line[0] for line in lines[1:3] if line.split()[1] == obs))


def action(answer):
    if answer is None:
        return "invalid"
    if answer == "終了":
        return "stop"
    x, y = answer.split()
    return "informative" if x != y else "redundant"


def decisions(events):
    choices = {}
    positions = [0] * 3
    codes = [0] * 3
    invalid = 0
    for event in events:
        _, kind, *indices = event["key"].split("/")
        key = (kind, *map(int, indices))
        if key in choices:
            raise ValueError("duplicate call")
        options, answer = display(event)
        invalid += answer is None
        if kind != "forced":
            v, o, x, y, a = study.STATES[key[1]]
            expected = ("X" if x == a else "") + ("Y" if y == a else "")
            if evidence(event) != expected:
                raise ValueError("inconsistent evidence")
        if kind == "joint":
            if expected == "XY" and answer == "両方":
                positions[list(options.values()).index("両方")] += 1
                codes[
                    "ABC".index(next(k for k, v in options.items() if v == "両方"))
                ] += 1
            answer = {"Xのみ": "X", "Yのみ": "Y", "両方": "XY"}.get(answer)
        elif kind in ("optional", "forced"):
            answer = action(answer)
        choices[key] = answer
    return choices, dict(
        ambiguous_by_code=codes, ambiguous_by_position=positions, invalid=invalid
    )


def rescore(c, arm):
    kept = {}
    counts = Counter(ambiguous=0, decisive=0, chain=0, chain_total=0, empty=0)
    size = 9 if arm == "joint" else 4
    vocab = [Counter(ambiguous=0, decisive=0) for _ in range(2)]
    for i, (v, o, x, y, a) in enumerate(study.STATES):
        for layout in range(size):
            if arm == "joint":
                answer = c["joint", i, layout]
            else:
                values = {k: c[k, i, layout] for k in "XY"}
                answer = (
                    None
                    if None in values.values()
                    else "".join(k for k in "XY" if values[k] == "残す")
                )
            kept[v, o, x, y, a, layout] = answer
            counts["empty"] += answer == ""
            key = "ambiguous" if x == y else "decisive"
            correct = answer == ("XY" if x == y else "X" if x == a else "Y")
            counts[key] += correct
            vocab[v][key] += correct
    for (v, o, x, y, a, r), first in kept.items():
        if x != y:
            continue
        for s, rotation in product(range(2), range(3)):
            counts["chain_total"] += 1
            if first != "XY" or c["forced", v, o, s, rotation] != "informative":
                continue
            outputs = [kept[v, o, s, 1 - s, outcome, r] for outcome in (0, 1)]
            counts["chain"] += outputs == (["X", "Y"] if s == 0 else ["Y", "X"])
    amb = counts["ambiguous"] / (8 * size)
    dec = counts["decisive"] / (16 * size)
    rates = dict(
        ambiguous=amb,
        decisive=dec,
        balanced=(amb + dec) / 2,
        chain=counts["chain"] / counts["chain_total"],
    )
    return rates, dict(**counts, vocabulary=vocab)


def audit(events, result):
    if len(events) != 624:
        raise ValueError("wrong call count")
    c, report = decisions(events)
    scores = {}
    for arm in study.ARMS:
        scores[arm], report[arm] = rescore(c, arm)
        if scores[arm] != result[arm]:
            raise ValueError("wrong survivor scores")
    separate = scores["separate"]
    passed = (
        min(separate["decisive"], separate["ambiguous"]) >= 0.80
        and separate["balanced"] - scores["joint"]["balanced"] >= 0.1 - 1e-12
    )
    if passed != result["improved"]:
        raise ValueError("wrong contrast")
    tie, single = [
        Counter(stop=0, informative=0, redundant=0, invalid=0) for _ in range(2)
    ]
    for i, (_, _, x, y, _) in enumerate(study.STATES):
        for s, r in product(range(2), range(4)):
            (tie if x == y else single)[c["optional", i, s, r]] += 1
    forced = sum(
        c["forced", v, o, s, r] == "informative"
        for v, o, s, r in product(range(2), range(2), range(2), range(3))
    )
    probe, stop = tie["informative"] / 64, single["stop"] / 128
    if (
        result["optional"] != dict(probe=probe, stop=stop, balanced=mean([probe, stop]))
        or result["forced"] != forced / 24
    ):
        raise ValueError("wrong experiment selection")
    return dict(
        **report,
        on_tie=tie,
        on_single=single,
        forced=forced,
        optional_pass=min(probe, stop) >= 0.80,
    )


if __name__ == "__main__":
    root = Path(sys.argv[1])
    events = [
        json.loads(line) for line in (root / "learn.jsonl").read_text().splitlines()
    ]
    report = audit(events, json.loads((root / "transfer.json").read_text()))
    report.update(
        calls=len(events),
        input_tokens=sum(e["input_tokens"] for e in events),
        output_tokens=sum(e["output_tokens"] for e in events),
        max_tokens=max(e["input_tokens"] + e["output_tokens"] for e in events),
        stops=Counter(e["reason"] for e in events),
    )
    print(json.dumps(report, indent=2, sort_keys=True))
