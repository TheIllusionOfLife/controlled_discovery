"""Retest informative histories in reverse order while matching the original seed."""

import argparse
import json
from collections import Counter
from copy import deepcopy
from pathlib import Path

import induction
from binary_update_audit import KEEP
from human_pilot import PROFILE
from memory_action_audit import display, read
from pilot import Ollama
from update_format_audit import lines

ROOT = Path(__file__).parent / "evidence/binary43"


def orders(ask):
    events = read(ROOT / "learn.jsonl")
    reference = {"\n".join(lines(e)): display(e)[1] for e in events}
    replies = {}
    stats = Counter()
    for e in events:
        _, i, case, kind, h, r = e["key"].split("/")
        if case[0] == case[1]:
            continue
        msg = lines(e)
        msg[1:4], msg[5:8] = msg[5:8], msg[1:4]
        body = deepcopy(e["body"])
        text = "\n".join(msg)
        body["messages"][0]["content"] = text
        response, reason = ask(e["key"].replace("binary43/", "order43/"), body)
        after = display(dict(body=body, response=response, reason=reason))[1]
        before = display(e)[1]
        replies[i, case, kind, h, r] = (before, after)
        stats["invalid"] += after is None
        stats["repeat"] += after is not None and after == reference[text]
        stats["calls"] += 1
    return replies, stats


def survivors(replies, i, case, kind, r, order):
    values = {h: replies[i, case, kind, h, r][order] for h in "XY"}
    if None in values.values():
        return None
    return "".join(h for h, v in values.items() if v == KEEP[kind])


def run(ask):
    replies, stats = orders(ask)
    scores = {k: Counter() for k in (*KEEP, "both")}
    pairs = {(i, case, r) for i, case, _, _, r in replies if case[0] == case[2]}
    if len(pairs) != 64 or len(replies) != 512:
        raise ValueError("incomplete order comparison")
    for i, case, r in sorted(pairs):
        other = case[:2] + case[1]
        success = {}
        for kind in KEEP:
            sets = [
                [survivors(replies, i, c, kind, r, j) for c in (case, other)]
                for j in range(2)
            ]
            success[kind] = [s == ["X", "Y"] for s in sets]
            scores[kind]["changed_sets"] += sum(
                a != b for a, b in zip(*sets, strict=True)
            )
        success["both"] = [all(success[k][j] for k in KEEP) for j in range(2)]
        for k, (original, reverse) in success.items():
            scores[k]["reverse"] += reverse
            scores[k]["gains"] += reverse and not original
            scores[k]["losses"] += original and not reverse
            scores[k]["correct_in_both_orders"] += original and reverse
    return dict(**scores, **stats)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("root", type=Path)
    parser.add_argument("--port", type=int, default=18473)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--replay", action="store_true")
    mode.add_argument("--resume", type=Path)
    args = parser.parse_args()
    model = None if args.replay else Ollama(args.port, PROFILE[0])
    if model and (model.version, model.runtime) != PROFILE[1:]:
        raise ValueError("model mismatch")
    with (args.root / "order.jsonl").open("r" if args.replay else "x") as log:
        result = induction.record(
            log, model, run, args.resume.read_text() if args.resume else ""
        )
    print(json.dumps(result, sort_keys=True, indent=2))


if __name__ == "__main__":
    main()
