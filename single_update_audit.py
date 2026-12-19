"""Independently replay judgments by matching the printed words in studies 43 and 44."""

import json
import sys
from collections import Counter, defaultdict
from pathlib import Path

import binary_update_audit as prior
from memory_action_audit import display, read
from update_format_audit import lines, surviving

ARMS = ("single", "table", "model", "direct")
WORDS = {"青", "赤", "失敗", "成功"}


def word(line):
    value = line.split()[1]
    if value not in WORDS:
        raise ValueError("unexpected vocabulary")
    return value


def decode(events):
    counts = {k: Counter() for k in ("single", "table", "combine")}
    choices = {}
    invalid = 0
    for e in events:
        msg = lines(e)
        _, arm, _, kind, r = e["key"].split("/")
        if tuple(msg[-2:]) != prior.MENUS[int(r)] or ("一致" in msg[-3]) != (
            kind == "match"
        ):
            raise ValueError("changed question or answers")
        if arm == "combine":
            flags = {"一致": True, "矛盾": False}
            labels = [s.split()[1] for s in msg[:2]]
            if any(x not in flags for x in labels):
                raise ValueError("unknown judgment")
            item = tuple(flags[x] for x in labels)
            truth = all(item)
        elif arm == "single":
            item = word(msg[0]), word(msg[1])
            truth = item[0] == item[1]
        else:
            h = msg[-3][2]
            item = tuple(msg[1:4]), h
            truth = word(next(line for line in msg[1:3] if line[0] == h)) == word(
                msg[3]
            )
        key = arm, item, kind, int(r)
        if key in choices:
            raise ValueError("duplicate request")
        _, answer = display(e)
        invalid += answer is None
        choices[key] = answer == prior.KEEP[kind] if answer else None
        counts[arm]["agree" if truth else "conflict"] += choices[key] == truth
    if len(choices) != 480:
        raise ValueError("incomplete grid")
    return choices, counts, invalid


def decide(choices, direct, key, blocks, kind, r):
    kept = {arm: [] for arm in ARMS}
    clean = True
    for h in "XY":
        inputs = []
        context = []
        for block in blocks:
            x = word(next(line for line in block[:2] if line.startswith(h)))
            a = word(block[2])
            inputs.append(choices["single", (x, a), kind, r])
            context.append(choices["table", (block, h), kind, r])
            clean &= inputs[-1] == (x == a)
        kept["direct"].append(direct[key, kind, h, r] == prior.KEEP[kind])
        kept["single"].append(None if None in inputs else all(inputs))
        kept["table"].append(None if None in context else all(context))
        kept["model"].append(
            None if None in inputs else choices["combine", tuple(inputs), kind, r]
        )
    return {
        arm: None
        if None in values
        else {h for h, keep in zip("XY", values, strict=True) if keep}
        for arm, values in kept.items()
    }, clean


def audit(events, result):
    choices, counts, invalid = decode(events)
    evidence, _ = prior.originals()
    direct = prior.decode(read(prior.ROOT / "binary43/learn.jsonl"), evidence)
    pairs = defaultdict(dict)
    scores = {
        arm: {k: Counter() for k in ("match", "conflict", "both")} for arm in ARMS
    }
    changes = {k: Counter() for k in ("direct", "model", "table")}
    report = dict(color=Counter(), outcome=Counter(), clean_pairs=0, model_on_clean=0)
    for key, ref in evidence.items():
        msg = lines(ref)
        blocks = (tuple(msg[1:4]), tuple(msg[5:8]))
        target = surviving(blocks[0]) & surviving(blocks[1])
        for r in range(4):
            correct = {}
            clean = True
            for kind in prior.KEEP:
                retained, ok = decide(choices, direct, key, blocks, kind, r)
                clean &= ok
                correct[kind] = {arm: v == target for arm, v in retained.items()}
                for arm, v in retained.items():
                    scores[arm][kind]["empty"] += v == set()
                    scores[arm][kind]["invalid"] += v is None
            correct["both"] = {
                arm: all(correct[k][arm] for k in prior.KEEP) for arm in ARMS
            }
            if len(surviving(blocks[1])) == 1:
                pairs[tuple(msg[:7]), r][next(iter(target))] = correct, clean
            else:
                for kind, values in correct.items():
                    for arm, passed in values.items():
                        scores[arm][kind][
                            "ambiguous" if len(target) == 2 else "preserve"
                        ] += passed
    for (msg, _), branches in pairs.items():
        x, c1 = branches["X"]
        y, c2 = branches["Y"]
        for kind in x:
            for arm in ARMS:
                scores[arm][kind]["pairs"] += x[kind][arm] and y[kind][arm]
        passed = {arm: x["both"][arm] and y["both"][arm] for arm in ARMS}
        report["color" if word(msg[3]) in ("青", "赤") else "outcome"].update(passed)
        report["clean_pairs"] += c1 and c2
        report["model_on_clean"] += c1 and c2 and passed["model"]
        for arm, c in changes.items():
            c["gains"] += passed["single"] and not passed[arm]
            c["losses"] += passed[arm] and not passed["single"]
    for arm, by_kind in scores.items():
        for kind, values in by_kind.items():
            if any(result[arm][kind][k] != v for k, v in values.items()):
                raise ValueError("incorrect endpoint")
    main = scores["single"]["both"]
    passed = (
        main["pairs"] >= 52
        and main["preserve"] >= 103
        and main["ambiguous"] >= 52
        and main["pairs"] - scores["direct"]["both"]["pairs"] >= 7
    )
    if (
        result["advance"] != passed
        or result["paired"] != changes
        or result["accuracy"] != {k: sum(v.values()) for k, v in counts.items()}
    ):
        raise ValueError("incorrect decision or component score")
    return dict(**report, correct_by_input=counts, invalid=invalid)


if __name__ == "__main__":
    root = Path(sys.argv[1])
    events = read(root / "learn.jsonl")
    report = audit(events, json.loads((root / "transfer.json").read_text()))
    report.update(
        calls=len(events),
        input_tokens=sum(e["input_tokens"] for e in events),
        output_tokens=sum(e["output_tokens"] for e in events),
        max_tokens=max(e["input_tokens"] + e["output_tokens"] for e in events),
        reasons=Counter(e["reason"] for e in events),
    )
    print(json.dumps(report, ensure_ascii=False, sort_keys=True, indent=2))
