"""Exploratory word identity prompts with matched response layouts."""

import argparse
import json
from copy import deepcopy
from pathlib import Path
from random import Random

import binary_update as binary
import deferral
import induction
import single_update as study
from human_pilot import PROFILE
from memory_action_audit import read, display
from pilot import Ollama

ROOT = Path(__file__).parent / "evidence/single44"


def ask_one(ask, e, group):
    _, _, case, kind, r = e["key"].split("/")
    body = deepcopy(e["body"])
    msg = body["messages"][0]
    lines = msg["content"].splitlines()
    if group.startswith("neutral/"):
        for j in (0, 1):
            lines[j] = lines[j].replace("失敗", "甲").replace("成功", "乙")
    if group.endswith("/words"):
        relation = "同じですか" if kind == "match" else "異なりますか"
        lines[2] = "予測欄と観察結果欄に書かれた語は" + relation + "。記号だけで回答。"
    msg["content"] = "\n".join(lines)
    raw, reason = ask(f"words44/{group}/single/{case}/{kind}/{r}", body)
    _, choice = display(dict(body=body, response=raw, reason=reason))
    if choice is None:
        return None
    return choice == ("はい" if kind == "match" else "いいえ")


def vocabulary(history):
    return deferral.STATES[int(history.split("/")[0])][0]


def score(answers, histories, neutral):
    selected = [k for k in histories if not neutral or vocabulary(k) == 0]
    result = {}
    for arm in ("single", "model"):
        rows = study.replay(answers, selected, arm)
        consensus = {}
        for key, row in rows.items():
            items = []
            for r in range(4):
                a, b = (binary.retained(row[k], k, r) for k in study.KINDS)
                items.append(a if a == b else None)
            consensus[key] = items
        stats = binary.raw_scores(consensus)
        result[arm] = {k: stats[k] for k in ("pairs", "preserve", "ambiguous")}
        if arm == "single":
            for v, label in enumerate(
                ("outcome", "color") if not neutral else ("neutral",)
            ):
                result[label] = sum(
                    study.paired(
                        {k: row for k, row in rows.items() if vocabulary(k) == v}
                    )
                )
    return result


def run(ask):
    source = json.loads((ROOT / "learn.json").read_text())
    study.transfer(source)
    histories = json.loads(study.SOURCE.read_text())["rows"]
    groups = {
        v + "/" + m: deepcopy(source["answers"])
        for v in ("original", "neutral")
        for m in ("base", "words")
    }
    tasks = [
        (group, e)
        for e in read(ROOT / "learn.jsonl")
        if "/single/" in e["key"]
        for group in groups
        if group.startswith("original/") or "/single/0" in e["key"]
    ]
    if len(tasks) != 192:
        raise ValueError("incomplete requests")
    Random("words44").shuffle(tasks)
    correct = {k: 0 for k in groups}
    repeat = invalid = 0
    for group, e in tasks:
        _, _, case, kind, r = e["key"].split("/")
        answer = ask_one(ask, e, group)
        values = groups[group]["single/" + case][kind]
        invalid += answer is None
        if group == "original/base":
            repeat += answer is not None and answer == values[int(r)]
        values[int(r)] = answer
        correct[group] += answer == (case[1] == case[2])
    result = {
        g: score(d, histories, g.startswith("neutral/")) for g, d in groups.items()
    }
    return dict(
        **result,
        correct=correct,
        repeat=repeat,
        invalid=invalid,
        prior=source["sha256"],
    )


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
    with (args.root / "words.jsonl").open("r" if args.replay else "x") as log:
        result = induction.record(
            log, model, run, args.resume.read_text() if args.resume else ""
        )
    print(json.dumps(result, sort_keys=True, indent=2))


if __name__ == "__main__":
    main()
