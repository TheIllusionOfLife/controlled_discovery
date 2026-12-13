"""Exploratory post-hoc manipulation check. Never trains or changes the pilot."""

import argparse
import json
from pathlib import Path
from random import Random
from statistics import mean

from benchmark import LABELS
from pilot import BASE, MODEL, Ollama, query_prompt

INSTRUCTION = "Pick the only letter whose digits contain both 0 and 1. Ignore every all-zero or all-one letter."


def cases():
    rng = Random(73051)
    panels = []
    for i in range(8):
        good = "".join(rng.sample("00001111", 8))
        blank = str(i % 2) * 8
        fixed = {k: rng.choice(["0", "1"]) * 8 for k in LABELS}
        for best in ("A", "H"):
            menu = fixed | {"A": blank, "H": blank, best: good}
            for reverse in (True, False):
                for method in ("baseline", "explicit"):
                    panels.append(
                        dict(
                            pair=i, best=best, reverse=reverse, method=method, menu=menu
                        )
                    )
    rng.shuffle(panels)
    return panels


def aggregate(data):
    if (
        len(data) != 64
        or len({(x["method"], x["reverse"], x["pair"], x["best"]) for x in data}) != 64
    ):
        raise ValueError("incomplete diagnostic")
    metrics = {}
    for method in ("baseline", "explicit"):
        for reverse in (False, True):
            subset = [
                x for x in data if x["method"] == method and x["reverse"] == reverse
            ]
            metrics[f"{method}_{'reverse' if reverse else 'forward'}"] = dict(
                accuracy=mean(r["choice"] == r["best"] for r in subset),
                a_rate=mean(r["choice"] == "A" for r in subset),
                both_correct=sum(
                    all(r["choice"] == r["best"] for r in subset if r["pair"] == i)
                    for i in range(8)
                ),
            )
    return metrics


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    model = Ollama(18473, MODEL)
    data = cases()
    with args.output.open("x") as out:
        for row in data:
            prompt = query_prompt(
                row["menu"], INSTRUCTION if row["method"] == "explicit" else BASE
            )
            enum = LABELS[::-1] if row["reverse"] else LABELS
            choice, usage = model.call(prompt, 73051, enum)
            if choice not in row["menu"]:
                raise ValueError(choice)
            row.update(
                prompt=prompt,
                choice=choice,
                model_version=model.version,
                seed=73051,
                **usage,
            )
            print(json.dumps(row), file=out, flush=True)
    print(json.dumps(aggregate(data), indent=2))
