"""Exploratory single-clause change to every primary letter request."""

import argparse
import json
from copy import deepcopy
from pathlib import Path

from applicability import ACTIONS
from execution import exchange, read_choice
from human_pilot import PROFILE
from pilot import Ollama

NOTE = "（なければ自分の選択）"


def paired(records, ask):
    rows = []
    for record in records:
        key = record["key"]
        if "/letters/" not in key:
            continue
        body = deepcopy(record["body"])
        message = body["messages"][0]
        original = message["content"]
        if original.count(ACTIONS[0]) != 1 or NOTE in original:
            raise ValueError("unexpected option")
        message["content"] = original.replace(ACTIONS[0], ACTIONS[0] + NOTE)
        before = read_choice("enum", record["response"], record["reason"])
        after = read_choice("enum", *ask("note/" + key, body))
        goal, _, label, position = key.split("/")[-4:]
        tool = "AB"[int(label)]
        rows.append(
            dict(
                key=key,
                goal=goal,
                position=int(position),
                before=before == tool if before else None,
                after=after == tool if after else None,
            )
        )
    return rows


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("root", type=Path)
    parser.add_argument("--replay", action="store_true")
    parser.add_argument("--port", type=int, default=18473)
    args = parser.parse_args()
    model = None if args.replay else Ollama(args.port, PROFILE[0])
    if model and (model.version, model.runtime) != PROFILE[1:]:
        raise ValueError("model mismatch")
    with (args.root / "note.jsonl").open("r" if args.replay else "x") as log:

        def ask(key, body):
            return exchange(log, model, key, body)

        with (args.root / "events.jsonl").open() as events:
            rows = paired(map(json.loads, events), ask)
        if len(rows) != 160 or (args.replay and log.read()):
            raise ValueError("unexpected transcript length")
        print(json.dumps(rows, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
