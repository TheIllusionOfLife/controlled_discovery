"""Exploratory replication changing only study 37's answer legend order."""

import argparse
import json
from copy import deepcopy
from pathlib import Path
from random import Random

import induction
import simplification
from human_pilot import PROFILE
from pilot import Ollama


def originals():
    path = Path(__file__).parent / "evidence/choice37/learn.jsonl"
    return [json.loads(line) for line in path.read_text().splitlines()]


BLOCKS = simplification.blocks()


def source(i):
    b = BLOCKS[i]
    x = [x for x in b.probes if x != b.informative][i // 2 % 2]
    return f"choice37/{i}/table/{i % 2}/update/{x}0"


def decode(text, reason):
    if reason == "stop":
        try:
            answer = json.loads(text)
        except json.JSONDecodeError:
            return None
        if answer in ("X", "Y", "Z"):
            return answer
    return None


def run(ask):
    old = {r["key"]: r for r in originals()}
    legends = ["Zは両方", "XはXのみ", "YはYのみ"]
    baseline = "、".join(legends[1:] + legends[:1])
    correct = [0] * 3
    previous_correct = repeat_agreement = same = invalid = 0
    rows = []
    for i in range(len(BLOCKS)):
        prev = old[source(i)]
        previous = decode(prev["response"], prev["reason"])
        previous_correct += previous == "Z"
        answers = [None] * 3
        for p in Random(f"order38/{i}").sample(range(3), 3):
            body = deepcopy(prev["body"])
            msg = body["messages"][0]
            if body["model"] != PROFILE[0] or msg["content"].count(baseline) != 1:
                raise ValueError("unexpected original")
            legend = "、".join(legends[-p:] + legends[:-p])
            msg["content"] = msg["content"].replace(baseline, legend)
            answers[p] = decode(*ask(f"order38/{i}/{p}", body))
            correct[p] += answers[p] == "Z"
        invalid += answers.count(None)
        same += None not in answers and len(set(answers)) == 1
        repeat_agreement += previous is not None and answers[2] == previous
        rows.append(dict(source=source(i), previous=previous, answers=answers))
    return dict(
        rows=rows,
        correct=correct,
        previous_correct=previous_correct,
        repeat_agreement=repeat_agreement,
        same=same,
        invalid=invalid,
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
    with (args.root / "order.jsonl").open("r" if args.replay else "x") as log:
        result = induction.record(
            log, model, run, args.resume.read_text() if args.resume else ""
        )
    print(json.dumps(result, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
