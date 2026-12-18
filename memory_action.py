"""Link archived survivor judgments to optional measurements and new evidence."""

import argparse
import json
from itertools import product
from pathlib import Path
from random import Random
from statistics import mean

import applicability
import deferral
import induction
from human_pilot import PROFILE
from pilot import Ollama, seed_for

PRIOR = Path(__file__).parent / "evidence/defer38/learn.json"
NOTES = ("none", "blank", "X", "Y", "XY")
POLICIES = ("none", "blank", "own", "other", "oracle", "always_both")
STATES = deferral.STATES


def truth(state):
    _, _, x, y, a = state
    return ("X" if x == a else "") + ("Y" if y == a else "")


def memory_bank():
    data = json.loads(PRIOR.read_text())
    if induction.digest({k: data[k] for k in ("rows", "forced")}) != data["sha256"]:
        raise ValueError("changed prior archive")
    return [deferral.survivors(row, "joint") for row in data["rows"]]


def donors(i):
    return [
        j for j, state in enumerate(STATES) if j != i and state[:2] == STATES[i][:2]
    ]


def menu(ask, i, note, sign):
    state = STATES[i]

    def inject(key, body):
        if note != "none":

            def status(k):
                if note == "blank":
                    return "不明"
                return "残す" if k in note else "棄却"

            line = "前回の判定 " + "、".join(
                k + "=" + status(k) for k in deferral.ORDERS[state[1]]
            )
            msg = body["messages"][0]
            first = deferral.context(state)
            msg["content"] = msg["content"].replace(first, first + "\n" + line, 1)
        body["options"]["num_ctx"] = 2048
        return ask(f"memory39/act/{i}/{note}/{sign}/{key.split('/')[-1]}", body)

    return deferral.measures(inject, state, sign, True)


def outcomes(state):
    return sorted(
        {
            f"{x}{y}{x if k == 'X' else y}"
            for x, y in product(range(2), repeat=2)
            for k in truth(state)
        }
    )


def update(ask, i, case):
    state = STATES[i]
    words = deferral.WORDS[state[0]]
    values = dict(zip("XY", map(int, case[:2]), strict=True))
    msg = "\n".join(
        [
            deferral.context(state),
            "追加観察",
            *(k + "の予測 " + words[values[k]] for k in deferral.ORDERS[state[1]]),
            "観察結果 " + words[int(case[2])],
            "二回の観察のどちらかと予測が矛盾する仮説だけを棄却してください。残る仮説を選んでください。記号だけで回答。",
        ]
    )
    answers = []
    for r in range(3):
        opts = deferral.rotate(["Xのみ", "Yのみ", "両方"], r)
        text = (
            msg
            + "\n"
            + "\n".join(k + " " + a for k, a in zip("ABC", opts, strict=True))
        )
        letter = applicability.answer(
            ask,
            f"memory39/update/{i}/{case}/{r}",
            text,
            list("ABC"),
            seed_for("update39", i),
        )
        answers.append(
            deferral.rotate(["X", "Y", "XY"], r)["ABC".index(letter)]
            if letter
            else None
        )
    return answers


def learn(ask):
    bank = memory_bank()
    rows = []
    for i, state in enumerate(STATES):
        rng = Random(f"memory39/{i}")
        actions = {
            note: [menu(ask, i, note, s) for s in range(2)]
            for note in rng.sample(NOTES, len(NOTES))
        }
        cases = outcomes(state)
        updates = {case: update(ask, i, case) for case in rng.sample(cases, len(cases))}
        rows.append(dict(memory=bank[i], actions=actions, updates=updates))
    return dict(rows=rows, sha256=induction.digest(rows))


def interventions(bank, i, j):
    return dict(
        own=[bank[i][j]],
        other=[bank[d][j] for d in donors(i)],
        none=["none"],
        blank=["blank"],
        oracle=[truth(STATES[i])],
        always_both=["XY"],
    )


def score(state, row, note):
    tie = len(truth(state)) == 2
    scores = []
    for s, menu_choices in enumerate(row["actions"][note]):
        for a in deferral.actions(menu_choices):
            success = 0
            if tie and a == 2:
                first = f"{s}{1 - s}"
                success = mean(
                    x == "X" and y == "Y"
                    for x, y in zip(
                        row["updates"][first + str(s)],
                        row["updates"][first + str(1 - s)],
                        strict=True,
                    )
                )
            scores.append((a == 2, a == 3, a in (0, 1), a is None, success))
    return dict(
        zip(
            ("informative", "stop", "redundant", "invalid", "resolved"),
            map(mean, zip(*scores, strict=True)),
            strict=True,
        )
    )


def transfer(archive):
    rows = archive["rows"]
    bank = memory_bank()
    if (
        induction.digest(rows) != archive["sha256"]
        or [r["memory"] for r in rows] != bank
    ):
        raise ValueError("changed responses or initial memory")
    per_state = []
    for i, (state, row) in enumerate(zip(STATES, rows, strict=True)):
        options = {n: score(state, row, n) for n in NOTES}
        policies = {}
        assignments = [interventions(bank, i, j) for j in range(9)]
        for policy in POLICIES:
            selected = [options[n] for plan in assignments for n in plan[policy]]
            policies[policy] = {
                k: mean(r[k] for r in selected) for k in options["none"]
            }
        per_state.append(policies)
    summary = {}
    for policy in POLICIES:
        tie = [
            r[policy]
            for r, state in zip(per_state, STATES, strict=True)
            if state[2] == state[3]
        ]
        single = [
            r[policy]
            for r, state in zip(per_state, STATES, strict=True)
            if state[2] != state[3]
        ]
        probe = mean(r["informative"] for r in tie)
        stop = mean(r["stop"] for r in single)
        summary[policy] = dict(
            probe=probe,
            stop=stop,
            balanced=(probe + stop) / 2,
            premature=mean(r["stop"] for r in tie),
            redundant=mean(r["redundant"] for r in tie),
            resolved=mean(r["resolved"] for r in tie),
        )
    own = summary["own"]
    advance = min(own["stop"], own["probe"]) >= 0.8 and all(
        own["balanced"] - summary[k]["balanced"] >= 0.1 - 1e-12
        for k in ("none", "blank", "other")
    )
    return dict(
        summary=summary, advance=advance, rows=per_state, sha256=archive["sha256"]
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
    print(json.dumps(result, indent=2, sort_keys=True, ensure_ascii=False))


if __name__ == "__main__":
    main()
