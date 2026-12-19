"""Judge each hypothesis separately on two observations with opposite questions."""

import argparse
import json
from collections import Counter
from copy import deepcopy
from itertools import product
from pathlib import Path
from random import Random

import deferral
import induction
from human_pilot import PROFILE
from memory_action_audit import read
from pilot import Ollama
from update_format import raw_scores

SOURCE = Path(__file__).parent / "evidence/format42/learn.jsonl"
QUESTIONS = {"match": "両方と一致", "conflict": "少なくとも一方と矛盾"}
LAYOUTS = deferral.layouts(2)


def question(ask, original, history, kind, who, r):
    body = deepcopy(original)
    msg = body["messages"][0]
    lines = msg["content"].splitlines()[:-1]
    lines.append(
        f"仮説{who}の予測は二回の観察結果の{QUESTIONS[kind]}しますか。記号だけで回答。"
    )
    layout = LAYOUTS[r]
    lines.extend(code + " " + ("はい", "いいえ")[index] for code, index in layout)
    msg["content"] = "\n".join(lines)
    body["format"]["enum"] = ["A", "B"]
    text, reason = ask(f"binary43/{history}/{kind}/{who}/{r}", body)
    if reason != "stop":
        return None
    try:
        choice = json.loads(text)
    except ValueError:
        return None
    return dict(layout)[choice] == 0 if choice in ("A", "B") else None


def learn(ask):
    rows = {}
    for event in read(SOURCE):
        key = event["key"]
        if "/raw/" not in key or not key.endswith("/0"):
            continue
        history = "/".join(key.split("/")[2:4])
        row = {kind: {h: [None] * 4 for h in "XY"} for kind in QUESTIONS}
        tasks = list(product(QUESTIONS, "XY", range(4)))
        Random(f"binary43/{history}").shuffle(tasks)
        for kind, who, r in tasks:
            row[kind][who][r] = question(ask, event["body"], history, kind, who, r)
        rows[history] = row
    if len(rows) != 80:
        raise ValueError("incomplete histories")
    return dict(rows=rows, sha256=induction.digest(rows))


def retained(answers, kind, r):
    if any(answers[h][r] is None for h in "XY"):
        return None
    return "".join(h for h in "XY" if answers[h][r] == (kind == "match"))


def opposite(a, b):
    return a is not None and b is not None and a != b


def sensitivity(rows, kind):
    counts = Counter()
    for history, row in rows.items():
        i, case = history.split("/")
        if case[0] == case[1] or case[0] != case[2]:
            continue
        other = rows[i + "/" + case[:2] + case[1]]
        for who in "XY":
            expected_on_x = who == ("X" if kind == "match" else "Y")
            for x, y in zip(row[kind][who], other[kind][who], strict=True):
                counts["flips"] += opposite(x, y)
                counts["correct_flips"] += opposite(x, y) and x == expected_on_x
    return counts


def transfer(data):
    rows = data["rows"]
    if induction.digest(rows) != data["sha256"]:
        raise ValueError("changed responses")
    combined = {}
    result = {}
    for kind in QUESTIONS:
        decisions = {
            k: [retained(row[kind], kind, r) for r in range(4)]
            for k, row in rows.items()
        }
        combined[kind] = decisions
        counts = raw_scores(decisions)
        counts["empty"] = sum(values.count("") for values in decisions.values())
        counts["yes"] = sum(
            row[kind][h].count(True) for row in rows.values() for h in "XY"
        )
        counts.update(sensitivity(rows, kind))
        result[kind] = counts
    consensus = {
        k: [
            a if a == b else None
            for a, b in zip(combined["match"][k], combined["conflict"][k], strict=True)
        ]
        for k in rows
    }
    joint = raw_scores(consensus)
    result["both"] = {k: joint[k] for k in ("pairs", "preserve", "ambiguous")}
    result["opposite_answers"] = sum(
        opposite(row["match"][h][r], row["conflict"][h][r])
        for row in rows.values()
        for h, r in product("XY", range(4))
    )
    result["advance"] = (
        min(joint["pairs"] / 64, joint["preserve"] / 128, joint["ambiguous"] / 64)
        >= 0.8
    )
    return dict(**result, sha256=data["sha256"])


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("phase", choices=("learn", "transfer"))
    parser.add_argument("root", type=Path)
    parser.add_argument("--port", type=int, default=18473)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--replay", action="store_true")
    mode.add_argument("--resume", type=Path)
    args = parser.parse_args()
    if args.phase == "transfer":
        result = transfer(json.loads((args.root / "learn.json").read_text()))
    else:
        model = None if args.replay else Ollama(args.port, PROFILE[0])
        if model and (model.version, model.runtime) != PROFILE[1:]:
            raise ValueError("model mismatch")
        with (args.root / "learn.jsonl").open("r" if args.replay else "x") as log:
            result = induction.record(
                log, model, learn, args.resume.read_text() if args.resume else ""
            )
    print(json.dumps(result, sort_keys=True, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
