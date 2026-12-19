"""Post-hoc sensitivity to the 100-character exclusion in study 45."""

import argparse
import json
from copy import deepcopy
from pathlib import Path

import comparison_transfer as study
import induction
from human_pilot import PROFILE
from memory_action_audit import read
from pilot import Ollama

ROOT = Path(__file__).parent / "evidence/transfer45"


def restore(event):
    text = " ".join(event["response"].split())
    labels = [word for pair in (*study.TARGETS, study.TRAIN) for word in pair]
    if event["reason"] != "stop" or len(text) <= 100 or any(w in text for w in labels):
        raise ValueError("not excluded solely for length")
    return text


def run(ask, expected=None):
    if expected is None:
        expected = json.loads((ROOT / "transfer.json").read_text())
    with (ROOT / "learn.jsonl").open() as log:
        archive = induction.record(log, None, study.learn)
    notes = archive["notes"]
    unique = list(dict.fromkeys(["", *notes["feedback"], *notes["practice"]]))
    with (ROOT / "transfer.jsonl").open() as log:
        bank = induction.record(log, None, lambda replay: study.collect(replay, unique))
    index = {arm: [unique.index(n) for n in ns] for arm, ns in notes.items()}
    index["bare"] = [0] * 4
    primary = dict(
        **study.score(bank, index),
        index=index,
        prior=archive["sha256"],
        sha256=induction.digest(bank),
    )
    if expected != primary:
        raise ValueError("changed primary results")

    # Add only the two missing prompts. No replacement of a completed choice.
    revised = deepcopy(index)
    events = {e["key"]: e for e in read(ROOT / "learn.jsonl")}
    extra = []
    for i, j in enumerate(index["practice"]):
        if not j:
            revised["practice"][i] = len(bank) + len(extra)
            extra.append(restore(events[f"learn45/practice/{i}"]))
    if len(extra) != 2:
        raise ValueError("unexpected practice exclusions")

    def record(key, body):
        return ask(key.replace("transfer45/", "length45/", 1), body)

    added = study.collect(record, extra)
    invalid = sum(
        values.count(None)
        for panel in added
        for rows in panel
        for row in rows.values()
        for values in row.values()
    )
    return dict(
        **study.score(bank + added, revised),
        lengths=list(map(len, extra)),
        prior=primary["sha256"],
        sha256=induction.digest(added),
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
    with (args.root / "length.jsonl").open("r" if args.replay else "x") as log:
        result = induction.record(
            log, model, run, args.resume.read_text() if args.resume else ""
        )
    print(json.dumps(result, sort_keys=True, indent=2))


if __name__ == "__main__":
    main()
