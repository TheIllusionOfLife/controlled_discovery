"""Counterbalance probe labels, display order and decoding order separately."""

import argparse
import json
from pathlib import Path
from random import Random
from statistics import mean

from benchmark import LABELS, split
from pilot import BASE, MODEL, Ollama, query_prompt

METHODS = {
    "goal": BASE,
    "abstract": "Choose the experiment with the greatest expected information gain about the hidden law.",
    "concrete": "For each letter count zeros and ones. Choose the letter with the smallest absolute difference between those counts.",
}


def cases():
    rng = Random(1214001)
    display, enum = [
        ["".join(rng.sample(LABELS, 8)) for _ in range(2)] for _ in range(2)
    ]
    letters = "".join(rng.sample(LABELS, 8)) * 2
    rows = []
    for block in range(8):
        columns = [
            "".join(rng.sample("1" * n + "0" * (8 - n), 8))
            for n in (4, 3, 5, 6, 2, 1, 7, rng.choice((1, 7)))
        ]
        for layout in range(8):
            start = block + (layout & 1)
            labels = letters[start : start + 8]
            assigned = dict(zip(labels, columns, strict=True))
            order = display[(layout >> 1) & 1]
            menu = {k: assigned[k] for k in order}
            for method in METHODS:
                rows.append(
                    dict(
                        block=block,
                        layout=layout,
                        labels=labels,
                        display=order,
                        enum=enum[layout >> 2],
                        menu=menu,
                        best=labels[0],
                        method=method,
                    )
                )
    rng.shuffle(rows)
    return rows


def score(row, choice):
    if choice not in row["menu"]:
        raise ValueError("invalid experiment")
    return dict(
        block=row["block"],
        layout=row["layout"],
        method=row["method"],
        hit=choice == row["best"],
        regret=1 - split(row["menu"][choice]),
    )


def summarize(records):
    keys = ("block", "layout", "method")

    def identities(rows):
        return sorted(tuple(r[k] for k in keys) for r in rows)

    if identities(records) != identities(cases()):
        raise ValueError("incomplete or duplicate presentations")
    metrics = {}
    for method in METHODS:
        subset = [r for r in records if r["method"] == method]
        metrics[method] = dict(
            hit_rate=mean(r["hit"] for r in subset),
            regret=mean(r["regret"] for r in subset),
            by_menu=[
                mean(r["regret"] for r in subset if r["block"] == b) for b in range(8)
            ],
        )
    passed = (
        metrics["concrete"]["hit_rate"] >= 0.5
        and metrics["goal"]["regret"] - metrics["concrete"]["regret"] >= 0.05
    )
    return dict(methods=metrics, passed=passed)


def run(path, replay, *, version=None, provider=None):
    version = (
        version
        or json.loads(Path("evidence/v1/config.json").read_text())["model_version"]
    )
    if not replay:
        model = provider or Ollama(18473, MODEL)
        if model.version != version:
            raise ValueError("wrong model")
    records = []
    with path.open("r" if replay else "x") as file:
        for row in cases():
            prompt = query_prompt(row["menu"], METHODS[row["method"]])
            request = row | dict(prompt=prompt, model_version=version, seed=1214001)
            if replay:
                response = json.loads(file.readline())
                if any(response[k] != v for k, v in request.items()):
                    raise ValueError("changed request")
                choice = response["choice"]
            else:
                choice, usage = model.call(prompt, request["seed"], row["enum"])
                print(
                    json.dumps(request | dict(choice=choice) | usage),
                    file=file,
                    flush=True,
                )
            records.append(score(row, choice))
        if replay and file.read():
            raise ValueError("unexpected trailing data")
    return summarize(records)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("path", type=Path)
    parser.add_argument("--replay", action="store_true")
    args = parser.parse_args()
    print(json.dumps(run(args.path, args.replay), indent=2))
