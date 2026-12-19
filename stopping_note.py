"""Exploratory paired removal of the updated judgment at the second decision."""

import argparse
import json
from collections import Counter
from copy import deepcopy
from pathlib import Path

import induction
import stopping
from human_pilot import PROFILE
from pilot import Ollama

SOURCE = Path(__file__).parent / "evidence/stopping40/learn.json"


def run(ask, source):
    stopping.transfer(source)
    rows = deepcopy(source["rows"])
    counts = {"should_stop": Counter(), "should_continue": Counter()}

    def without_note(key, body):
        _, _, i, case, _, layout = key.split("/")
        message = body["messages"][0]
        lines = message["content"].splitlines()
        message["content"] = "\n".join(
            line for line in lines if not line.startswith("更新後の判定 ")
        )
        body["options"]["num_ctx"] = 2048
        return ask(f"note40/{i}/{case}/{layout}", body)

    for i, row in enumerate(rows):
        state = stopping.STATES[i]
        updates = stopping.prior()["rows"][i]["updates"]
        for case, by_kept in row["after"].items():
            answers = stopping.decide(without_note, i, case, next(iter(by_kept)))
            tied = state[2] == state[3] and case[0] == case[1]
            target = "continue" if tied else "stop"
            score = counts["should_" + target]
            for kept in updates[case]:
                for old, new in zip(by_kept[kept], answers, strict=True):
                    score["total"] += 1
                    score["correct"] += new == target
                    score["gains"] += old != target and new == target
                    score["losses"] += old == target and new != target
                    score["invalid"] += new is None
            row["after"][case] = dict.fromkeys(by_kept, answers)

    return dict(
        **counts,
        prior=source["sha256"],
        complete={
            arm: stopping.summarize(rows, arm)["complete"]
            for arm in ("joint", "split", "routed")
        },
    )


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("root", type=Path)
    parser.add_argument("--port", type=int, default=18473)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--replay", action="store_true")
    mode.add_argument("--resume", type=Path)
    args = parser.parse_args()
    source = json.loads(SOURCE.read_text())
    model = None if args.replay else Ollama(args.port, PROFILE[0])
    if model and (model.version, model.runtime) != PROFILE[1:]:
        raise ValueError("model mismatch")
    with (args.root / "note.jsonl").open("r" if args.replay else "x") as log:
        result = induction.record(
            log,
            model,
            lambda ask: run(ask, source),
            args.resume.read_text() if args.resume else "",
        )
    print(json.dumps(result, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
