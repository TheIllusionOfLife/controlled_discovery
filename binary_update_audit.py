"""Reconstruct both polarities from displayed questions and noiseless observations."""

import json
import sys
from collections import Counter, defaultdict
from pathlib import Path

from memory_action_audit import LABELS, display, read
from update_format_audit import lines, surviving

ROOT = Path(__file__).parent / "evidence"
KEEP = {"match": "はい", "conflict": "いいえ"}
MENUS = [
    ("A はい", "B いいえ"),
    ("B いいえ", "A はい"),
    ("A いいえ", "B はい"),
    ("B はい", "A いいえ"),
]


def originals():
    evidence = {}
    choices = defaultdict(dict)
    for e in read(ROOT / "format42/learn.jsonl"):
        if "/raw/" not in e["key"]:
            continue
        _, _, i, case, r = e["key"].split("/")
        key = i, case
        evidence[key] = e
        choices["name", key][int(r)] = (
            LABELS[json.loads(e["response"])] if e["reason"] == "stop" else None
        )
    for e in read(ROOT / "contradiction41/learn.jsonl"):
        if "/direct/" not in e["key"]:
            continue
        _, _, i, case, _, r = e["key"].split("/")
        if lines(e)[:8] != lines(evidence[i, case])[:8]:
            raise ValueError("inconsistent baselines")
        choices["letter", (i, case)][int(r)] = LABELS[display(e)[1]]
    return evidence, choices


def decode(events, evidence):
    answers = {}
    for event in events:
        _, i, case, kind, h, r = event["key"].split("/")
        ref = evidence[i, case]
        msg = lines(event)
        if (
            msg[:8] != lines(ref)[:8]
            or event["body"]["options"] != ref["body"]["options"]
            or len(msg) != 11
            or tuple(msg[9:]) != MENUS[int(r)]
        ):
            raise ValueError("changed evidence or menu")
        phrase = "両方と一致" if kind == "match" else "少なくとも一方と矛盾"
        if (
            msg[8]
            != f"仮説{h}の予測は二回の観察結果の{phrase}しますか。記号だけで回答。"
        ):
            raise ValueError("changed polarity or target")
        key = (i, case), kind, h, int(r)
        if key in answers:
            raise ValueError("duplicate event")
        answers[key] = display(event)[1]
    if len(answers) != 1280:
        raise ValueError("incomplete transcript")
    return answers


def differs(x, y):
    return None not in (x, y) and x != y


def audit(events, result):
    evidence, choices = originals()
    answers = decode(events, evidence)
    report = {
        k: Counter()
        for k in ("match", "conflict", "outcome", "color", "letter", "name")
    }
    scores = {k: Counter() for k in (*KEEP, "both")}
    pairs = defaultdict(dict)
    opposite = 0
    for key, ref in evidence.items():
        msg = lines(ref)
        first, second = surviving(msg[1:4]), surviving(msg[5:8])
        target = "".join(sorted(first & second))
        if len(second) == 1:
            pairs[tuple(msg[:7])][target] = key
        for kind, keep in KEEP.items():
            stats = report[kind]
            for h in "XY":
                values = [answers[key, kind, h, r] for r in range(4)]
                stats["correct"] += sum(
                    val is not None and (val == keep) == (h in target) for val in values
                )
                stats["move"] += sum(
                    differs(values[a], values[b]) for a, b in ((0, 1), (2, 3))
                )
                stats["relabel"] += sum(
                    differs(values[a], values[b]) for a, b in ((0, 3), (1, 2))
                )
                scores[kind]["yes"] += values.count("はい")
            for r in range(4):
                picked = {h: answers[key, kind, h, r] for h in "XY"}
                decision = (
                    None
                    if None in picked.values()
                    else "".join(h for h, v in picked.items() if v == keep)
                )
                choices[kind, key][r] = decision
                scores[kind]["invalid"] += decision is None
                scores[kind]["empty"] += decision == ""
            decisions = list(choices[kind, key].values())
            scores[kind]["consistent"] += (
                None not in decisions and len(set(decisions)) == 1
            )
        for r in range(4):
            opposite += sum(
                differs(answers[key, "match", h, r], answers[key, "conflict", h, r])
                for h in "XY"
            )
        if len(second) == 2:
            group = "preserve" if len(first) == 1 else "ambiguous"
            for kind in (*KEEP, "letter", "name"):
                out = scores[kind] if kind in KEEP else report[kind]
                out[group] += list(choices[kind, key].values()).count(target)
            scores["both"][group] += sum(
                all(choices[k, key][r] == target for k in KEEP) for r in range(4)
            )
    for msg, branches in pairs.items():
        x, y = branches["X"], branches["Y"]
        vocab = report["color" if msg[3].split()[1] in ("青", "赤") else "outcome"]
        for r in range(4):
            success = {}
            for kind, keep in KEEP.items():
                success[kind] = (
                    choices[kind, x][r] == "X" and choices[kind, y][r] == "Y"
                )
                for h in "XY":
                    a, b = answers[x, kind, h, r], answers[y, kind, h, r]
                    scores[kind]["flips"] += differs(a, b)
                    scores[kind]["correct_flips"] += (
                        differs(a, b) and (a if h == "X" else b) == keep
                    )
            success["both"] = all(success.values())
            for k, v in success.items():
                scores[k]["pairs"] += v
                vocab[k] += v
        for k in ("letter", "name"):
            report[k]["pairs"] += sum(
                choices[k, x][r] == "X" and choices[k, y][r] == "Y" for r in range(3)
            )
    both = scores["both"]
    passed = both["pairs"] >= 52 and both["ambiguous"] >= 52 and both["preserve"] >= 103
    if (
        result["opposite_answers"] != opposite
        or result["advance"] != passed
        or any(dict(v) != result[k] for k, v in scores.items())
    ):
        raise ValueError("incorrect scores")
    return report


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
