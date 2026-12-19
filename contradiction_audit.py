"""Rebuild the three decisions from printed predictions, observations and menus."""

import json
import sys
from collections import Counter, defaultdict
from itertools import product
from pathlib import Path

from memory_action_audit import LABELS, display, read

CONFLICT = {"Xのみ": "X", "Yのみ": "Y", "なし": "N", "不明": "?"}
ARMS = ("direct", "blank", "own", "oracle", "rule")


def mismatch(observation):
    x, y, observed = observation
    return next(
        (line[0] for line in (x, y) if line.split()[1] != observed.split()[1]), "N"
    )


def decode(events):
    old = {
        e["key"]: e
        for e in read(Path(__file__).parent / "evidence/memory39/learn.jsonl")
        if "/update/" in e["key"]
    }
    checks = {}
    answers = {}
    stats = Counter()
    for event in events:
        _, stage, i, *args = event["key"].split("/")
        lines = event["body"]["messages"][0]["content"].splitlines()
        _, label = display(event)
        stats["invalid"] += label is None
        first = tuple(lines[1:4])
        if stage == "check":
            original = old[f"memory39/update/{i}/000/0"]["body"]["messages"][0][
                "content"
            ]
            if lines[:4] != original.splitlines()[:4]:
                raise ValueError("changed check")
            key = first, args[0]
            if key in checks:
                raise ValueError("duplicate check")
            checks[key] = CONFLICT.get(label)
            continue
        case, note, r = args
        source = old[f"memory39/update/{i}/{case}/{r}"]
        ref = source["body"]
        if note == "direct":
            if event["body"] != ref:
                raise ValueError("changed direct request")
            stats["repeat"] += label == display(source)[1]
            stats["direct_requests"] += 1
        else:
            printed = "".join(CONFLICT[k] for k in lines[8].split()[-1].split("、"))
            if (
                printed != note
                or lines[:8] + lines[9:] != ref["messages"][0]["content"].splitlines()
            ):
                raise ValueError("changed intervention")
        key = first, tuple(lines[5:8]), note, r
        if key in answers:
            raise ValueError("duplicate intervention")
        answers[key] = LABELS.get(label)
    if len(checks) != 72 or stats["direct_requests"] != 240:
        raise ValueError("incomplete grid")
    return checks, answers, stats


def audit(events, result):
    checks, answers, stats = decode(events)
    summary = {arm: Counter() for arm in ARMS}
    changes = {arm: Counter() for arm in ("direct", "blank")}
    vocab = defaultdict(Counter)
    order = defaultdict(Counter)
    pairs = defaultdict(dict)
    used = set()
    layouts = "012"
    for first, second in sorted({(f, s) for f, s, _, _ in answers}):
        truth = mismatch(first) + mismatch(second)
        target = "".join(k for k in "XY" if k not in truth)

        def lookup(note, r):
            key = first, second, note, r
            if key not in answers:
                raise ValueError("missing intervention")
            used.add(key)
            return answers[key]

        for a, b, r in product(layouts, repeat=3):
            x, y = checks[first, a], checks[second, b]
            flags = x + y if x and y else None
            predictions = {
                "direct": lookup("direct", r),
                "blank": lookup("??", r),
                "own": lookup(flags, r) if flags else None,
                "oracle": lookup(truth, r),
                "rule": "".join(k for k in "XY" if k not in flags) if flags else None,
            }
            if truth[1] == "N":
                group = "ambiguous" if len(target) == 2 else "preserve"
                for arm in ARMS:
                    summary[arm][group] += predictions[arm] == target
            else:
                predictions["flipped"] = lookup("N" + target, r)
                pairs[first, second[:2], a, b, r][target] = predictions, flags == truth
    if len(used) != len(answers) or len(pairs) != 432:
        raise ValueError("unexpected grid")
    for (first, *_), pair in pairs.items():
        left, ok1 = pair["X"]
        right, ok2 = pair["Y"]
        stats["both_checks_correct"] += ok1 and ok2
        results = {arm: left[arm] == "X" and right[arm] == "Y" for arm in left}
        stats["own_correct_given_correct_checks"] += ok1 and ok2 and results["own"]
        stats["flipped_pairs"] += results["flipped"]
        for arm, c in summary.items():
            c["same"] += bool(left[arm]) and left[arm] == right[arm]
            c["single"] += sum((left[arm] == "X", right[arm] == "Y"))
            c["pairs"] += results[arm]
            vocab["青" if first[0].split()[1] in ("青", "赤") else "失敗"][arm] += (
                results[arm]
            )
            order[first[0][0] + first[1][0]][arm] += results[arm]
        for arm, c in changes.items():
            c["gains"] += results["own"] and not results[arm]
            c["losses"] += results[arm] and not results["own"]
    isolated = Counter()
    for (obs, _), answer in checks.items():
        isolated["none" if mismatch(obs) == "N" else "one"] += mismatch(obs) == answer
    own = summary["own"]
    passed = (
        own["pairs"] >= 346
        and all(c["gains"] - c["losses"] >= 44 for c in changes.values())
        and own["preserve"] >= summary["direct"]["preserve"]
        and own["ambiguous"] >= summary["direct"]["ambiguous"]
    )
    expected = dict(
        **summary,
        checks=isolated,
        changes=changes,
        flipped_pairs=stats["flipped_pairs"],
        advance=passed,
    )
    if any(result[k] != v for k, v in expected.items()):
        raise ValueError("incorrect scores")
    return dict(**stats, vocabulary=vocab, order=order)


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
