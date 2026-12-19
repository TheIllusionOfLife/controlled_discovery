"""Explore a joint response that spells out both hypothesis names."""

import argparse
import json
from collections import Counter
from pathlib import Path

import induction
import update_format as study
from human_pilot import PROFILE
from memory_action_audit import read
from pilot import Ollama

SOURCE = Path(__file__).parent / "evidence/format42"


def run(ask):
    data = json.loads((SOURCE / "learn.json").read_text())
    study.transfer(data)
    previous = json.loads((study.ROOT / "learn.json").read_text())
    changes = Counter()
    frequencies = {"raw": Counter(), "name": Counter()}
    for e in read(SOURCE / "learn.jsonl"):
        _, kind, i, case, r = e["key"].split("/")
        if kind not in frequencies:
            continue
        body = e["body"]
        menu = body["format"]["enum"]
        menu[menu.index("両方")] = "XとY"
        text, reason = ask(f"both42/{kind}/{i}/{case}/{r}", body)
        try:
            answer = json.loads(text)
        except ValueError:
            answer = None
        valid = reason == "stop" and answer in menu
        decoded = {"Xのみ": "X", "Yのみ": "Y", "XとY": "XY"}[answer] if valid else None
        key = f"{i}/{case}"
        values = data["raw"][key] if kind == "raw" else data["rows"][key]["name"]
        changes[kind] += decoded != values[int(r)]
        frequencies[kind][decoded or "invalid"] += 1
        values[int(r)] = decoded
    return dict(
        prior=data["sha256"],
        changes=changes,
        frequencies=frequencies,
        name=study.summaries(data["rows"], "name", previous),
        raw=study.raw_scores(data["raw"]),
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
    with (args.root / "both.jsonl").open("r" if args.replay else "x") as log:
        result = induction.record(
            log, model, run, args.resume.read_text() if args.resume else ""
        )
    print(json.dumps(result, sort_keys=True, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
