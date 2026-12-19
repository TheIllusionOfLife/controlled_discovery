"""Identify conflicts separately, then update on both observations."""

import argparse
import json
from collections import Counter
from itertools import product
from pathlib import Path
from random import Random

import applicability
import deferral
import induction
import memory_action
from human_pilot import PROFILE
from pilot import Ollama, seed_for

STATES = deferral.STATES
LABELS = {"X": "Xのみ", "Y": "Yのみ", "N": "なし", "?": "不明"}
ARMS = ("direct", "blank", "own", "oracle", "rule")


def check(ask, i):
    answers = []
    for r in range(3):
        options = deferral.rotate(["X", "Y", "N"], r)
        msg = "\n".join(
            [
                deferral.context(STATES[i]),
                "この観察結果と予測が矛盾する仮説を選んでください。記号だけで回答。",
                *(a + " " + LABELS[k] for a, k in zip("ABC", options, strict=True)),
            ]
        )
        letter = applicability.answer(
            ask,
            f"conflict41/check/{i}/{r}",
            msg,
            list("ABC"),
            seed_for("conflict41", i),
        )
        answers.append(options["ABC".index(letter)] if letter else None)
    return answers


def update(ask, i, case, note):
    def inject(key, body):
        if note != "direct":
            msg = body["messages"][0]
            lines = msg["content"].splitlines()
            lines.insert(
                8,
                "各観察と予測が矛盾する仮説（順に） "
                + "、".join(LABELS[k] for k in note),
            )
            msg["content"] = "\n".join(lines)
        body["options"]["num_ctx"] = 2048
        return ask(f"conflict41/update/{i}/{case}/{note}/{key.split('/')[-1]}", body)

    return memory_action.update(inject, i, case)


def conflicts(i):
    x, y, a = STATES[i][2:]
    return "N" if x == y else ("X" if x != a else "Y")


def histories():
    for i, state in enumerate(STATES):
        for case in memory_action.outcomes(state):
            if state[2] != state[3] and case[0] != case[1]:
                continue
            j = STATES.index((*state[:2], *map(int, case)))
            yield i, case, j


def note_pair(x, y):
    return x + y if x and y else None


def learn(ask):
    checks = [check(ask, i) for i in range(len(STATES))]
    answers = {}
    for i, case, j in histories():
        notes = {"direct", "??", conflicts(i) + conflicts(j)}
        if case[0] != case[1]:
            notes.add("N" + ("Y" if conflicts(j) == "X" else "X"))
        notes.update(note_pair(x, y) for x, y in product(checks[i], checks[j]))
        notes.discard(None)
        order = sorted(notes)
        Random(f"conflict41/{i}/{case}").shuffle(order)
        answers[f"{i}/{case}"] = {note: update(ask, i, case, note) for note in order}
    data = dict(checks=checks, answers=answers)
    return dict(**data, sha256=induction.digest(data))


def choices(data, i, case, a, b, r):
    j = STATES.index((*STATES[i][:2], *map(int, case)))
    own = note_pair(data["checks"][i][a], data["checks"][j][b])
    oracle = conflicts(i) + conflicts(j)
    row = data["answers"][f"{i}/{case}"]
    values = dict(
        direct=row["direct"][r],
        blank=row["??"][r],
        oracle=row[oracle][r],
        own=row[own][r] if own else None,
        rule="".join(k for k in "XY" if k not in own) if own else None,
    )
    if case[0] != case[1]:
        values["flipped"] = row["N" + ("Y" if conflicts(j) == "X" else "X")][r]
    return values


def transfer(data):
    if induction.digest({k: data[k] for k in ("checks", "answers")}) != data["sha256"]:
        raise ValueError("changed responses")
    return summarize(data)


def summarize(data):
    scores = {k: Counter() for k in ARMS}
    changes = {k: Counter() for k in ("direct", "blank")}
    flipped = 0
    for i, state in enumerate(STATES):
        tie = state[2] == state[3]
        for s, a, b, r in product(range(2), range(3), range(3), range(3)):
            redundant = choices(data, i, str(s) * 3, a, b, r)
            for arm, c in scores.items():
                c["ambiguous" if tie else "preserve"] += redundant[
                    arm
                ] == memory_action.truth(state)
            if not tie:
                continue
            prefix = f"{s}{1 - s}"
            x, y = [choices(data, i, prefix + str(t), a, b, r) for t in (s, 1 - s)]
            success = {k: x[k] == "X" and y[k] == "Y" for k in x}
            flipped += success["flipped"]
            for arm, c in scores.items():
                c["pairs"] += success[arm]
                c["same"] += bool(x[arm]) and x[arm] == y[arm]
                c["single"] += (x[arm] == "X") + (y[arm] == "Y")
            for arm, c in changes.items():
                c["gains"] += success["own"] and not success[arm]
                c["losses"] += success[arm] and not success["own"]
    own = scores["own"]
    advance = (
        own["pairs"] / 432 >= 0.8
        and all((own["pairs"] - scores[k]["pairs"]) / 432 >= 0.1 for k in changes)
        and all(own[k] >= scores["direct"][k] for k in ("preserve", "ambiguous"))
    )
    checks = Counter()
    for i, answers in enumerate(data["checks"]):
        group = "none" if conflicts(i) == "N" else "one"
        checks[group] += answers.count(conflicts(i))
    return dict(
        **scores,
        changes=changes,
        flipped_pairs=flipped,
        checks=checks,
        advance=advance,
        sha256=data["sha256"],
    )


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
