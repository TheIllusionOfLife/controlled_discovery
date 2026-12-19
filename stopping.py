"""Separate the decision to continue from experiment selection, then decide again."""

import argparse
import json
from functools import cache
from pathlib import Path
from statistics import mean

import applicability
import deferral
import induction
from human_pilot import PROFILE
from pilot import Ollama, seed_for

STATES = deferral.STATES
NAMES = {"X": "Xのみ", "Y": "Yのみ", "XY": "両方"}
SOURCE = Path(__file__).parent / "evidence/memory39/learn.json"


@cache
def prior():
    data = json.loads(SOURCE.read_text())
    if induction.digest(data["rows"]) != data["sha256"]:
        raise ValueError("prior mismatch")
    return data


def decide(ask, i, case=None, kept=None):
    state = STATES[i]
    v, o = state[:2]
    key = f"stop40/before/{i}"
    lines = [deferral.context(state)]
    if case:
        key = f"stop40/after/{i}/{case}/{kept}"
        words = deferral.WORDS[v]
        values = dict(zip("XY", map(int, case[:2]), strict=True))
        lines.extend(
            [
                "追加観察",
                *(k + "の予測 " + words[values[k]] for k in deferral.ORDERS[o]),
                "観察結果 " + words[int(case[2])],
                "更新後の判定 " + NAMES[kept],
            ]
        )
    lines.append(
        "観察から一方に絞れる場合は終了、まだ両方が残る場合は継続を選んでください。記号だけで回答。"
    )
    answers = []
    for r, layout in enumerate(deferral.layouts(2)):
        msg = "\n".join(lines + [k + " " + ("終了", "継続")[j] for k, j in layout])
        letter = applicability.answer(
            ask, f"{key}/{r}", msg, list("AB"), seed_for("stop40", i)
        )
        answers.append(("stop", "continue")[dict(layout)[letter]] if letter else None)
    return answers


def actions(ask, i, sign, stage):
    state = STATES[i]

    def run(key, body):
        body["options"]["num_ctx"] = 2048
        if stage == "pick":
            message = body["messages"][0]
            lines = message["content"].splitlines()
            lines[4] = (
                "追加実験を行います。一回で二つの仮説を区別できる実験を選んでください。"
            )
            options = [line for line in lines[-4:] if not line.endswith(" 終了")]
            if len(options) != 3:
                raise ValueError("missing stop option")
            message["content"] = "\n".join(lines[:-4] + options)
            body["format"]["enum"] = [line[0] for line in options]
        return ask(f"stop40/{stage}/{i}/{sign}/{key.split('/')[-1]}", body)

    letters = deferral.measures(run, state, sign, True)
    return [
        None if stage == "pick" and a == 3 else a for a in deferral.actions(letters)
    ]


def learn(ask):
    data = prior()
    rows = []
    for i, source in enumerate(data["rows"]):
        row = {"before": decide(ask, i)}
        for stage in ("joint", "pick") if i % 2 == 0 else ("pick", "joint"):
            row[stage] = [actions(ask, i, s, stage) for s in range(2)]
        row["after"] = {
            case: {kept: decide(ask, i, case, kept) for kept in sorted(set(results))}
            for case, results in source["updates"].items()
        }
        rows.append(row)
    return dict(rows=rows, sha256=induction.digest(rows), prior=data["sha256"])


def resolution(row, source, s):
    cases = [f"{s}{1 - s}{a}" for a in (s, 1 - s)]
    updated = []
    complete = []
    for r in range(3):
        kept = [source["updates"][case][r] for case in cases]
        correct = kept == ["X", "Y"]
        updated.append(correct)
        for g in range(4):
            complete.append(
                correct
                and all(
                    row["after"][case][k][g] == "stop"
                    for case, k in zip(cases, kept, strict=True)
                )
            )
    return mean(updated), mean(complete)


def initial(row, source, arm, s, r):
    if arm == "joint":
        return [row["joint"][s][r]]
    pick = row["pick"][s][r]
    if arm == "routed":
        return [pick if k == "XY" else 3 for k in source["memory"]]
    return [{"continue": pick, "stop": 3}.get(k) for k in row["before"]]


def summarize(rows, arm):
    tie = []
    stop = []
    for state, row, source in zip(STATES, rows, prior()["rows"], strict=True):
        for s in range(2):
            if state[2] == state[3]:
                updated, complete = resolution(row, source, s)
            for r in range(4):
                for a in initial(row, source, arm, s, r):
                    if state[2] != state[3]:
                        stop.append(a == 3)
                    else:
                        tie.append(
                            (
                                a == 2,
                                a == 3,
                                a in (0, 1),
                                a is None,
                                updated if a == 2 else 0,
                                complete if a == 2 else 0,
                            )
                        )
    scores = dict(
        zip(
            ("probe", "premature", "redundant", "invalid", "updated", "complete"),
            map(mean, zip(*tie, strict=True)),
            strict=True,
        )
    )
    scores.update(stop=mean(stop), balanced=(mean(stop) + scores["probe"]) / 2)
    return scores


def transfer(archive):
    if (
        induction.digest(archive["rows"]) != archive["sha256"]
        or archive["prior"] != prior()["sha256"]
    ):
        raise ValueError("changed answers")
    result = {
        arm: summarize(archive["rows"], arm) for arm in ("joint", "split", "routed")
    }
    split = result["split"]
    result["advance"] = (
        min(split["probe"], split["stop"]) >= 0.8
        and split["balanced"] - result["joint"]["balanced"] >= 0.1 - 1e-12
    )
    return result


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
    print(json.dumps(result, indent=2, sort_keys=True, ensure_ascii=False))


if __name__ == "__main__":
    main()
