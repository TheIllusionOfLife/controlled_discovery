"""Exploratory retest with the conflict judgments as the only evidence."""

import argparse
import json
from collections import Counter
from copy import deepcopy
from pathlib import Path

import contradiction
import induction
from human_pilot import PROFILE
from pilot import Ollama

SOURCE = Path(__file__).parent / "evidence/contradiction41/learn.json"


def run(ask, archive):
    contradiction.transfer(archive)
    data = deepcopy(archive)
    cache = {}

    def omit(key, body):
        _, _, i, _, note, r = key.split("/")
        msg = body["messages"][0]
        lines = msg["content"].splitlines()
        msg["content"] = "\n".join(lines[:1] + lines[8:])
        short = f"only41/{i}/{note}/{r}"
        if short not in cache:
            cache[short] = body, ask(short, body)
        request, response = cache[short]
        if request != body:
            raise ValueError("different requests share a key")
        return response

    for history, row in data["answers"].items():
        i, case = history.split("/")
        for note in row:
            if note not in ("direct", "??"):
                row[note] = contradiction.update(omit, int(i), case, note)
    letters = Counter()
    for _, (raw, reason) in cache.values():
        try:
            code = json.loads(raw)
        except ValueError:
            code = None
        letters[
            code if reason == "stop" and code in ("A", "B", "C") else "invalid"
        ] += 1
    result = contradiction.summarize(data)
    return dict(
        prior=archive["sha256"],
        calls=len(cache),
        letters=letters,
        own=result["own"],
        oracle=result["oracle"],
        flipped_pairs=result["flipped_pairs"],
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
    source = json.loads(SOURCE.read_text())
    with (args.root / "only.jsonl").open("r" if args.replay else "x") as log:
        result = induction.record(
            log,
            model,
            lambda ask: run(ask, source),
            args.resume.read_text() if args.resume else "",
        )
    print(json.dumps(result, sort_keys=True, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
