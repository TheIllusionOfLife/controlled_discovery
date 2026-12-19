"""Compare one prediction at a time and combine the same judgments in two ways."""

import argparse
import json
from collections import Counter
from itertools import product
from pathlib import Path
from random import Random

import applicability
import binary_update as binary
import deferral
import induction
from human_pilot import PROFILE
from pilot import Ollama, seed_for

SOURCE = Path(__file__).parent / "evidence/binary43/learn.json"
KINDS = ("match", "conflict")
LABELS = ("矛盾", "一致")


def cases():
    for v, x, a in product(range(2), repeat=3):
        words = deferral.WORDS[v]
        text = f"予測 {words[x]}\n観察結果 {words[a]}\n予測は観察結果と"
        yield f"single/{v}{x}{a}", text, x == a, seed_for("single44", v)
    for i, state in enumerate(deferral.STATES):
        for who, x in zip("XY", state[2:4], strict=True):
            text = deferral.context(state) + f"\n仮説{who}の予測は観察結果と"
            yield f"table/{i}{who}", text, x == state[4], seed_for("update39", i)
    for x, y in product(range(2), repeat=2):
        text = f"一回目の判定 {LABELS[x]}\n二回目の判定 {LABELS[y]}\n二回の判定は"
        yield f"combine/{x}{y}", text, bool(x and y), seed_for("combine44", 0)


def ask_one(ask, key, text, seed, kind, r):
    if key.startswith("combine/"):
        question = (
            "両方とも一致ですか。"
            if kind == "match"
            else "少なくとも一方が矛盾ですか。"
        )
    else:
        question = ("一致" if kind == "match" else "矛盾") + "しますか。"
    layout = binary.LAYOUTS[r]
    msg = "\n".join(
        [
            text + question + "記号だけで回答。",
            *(a + " " + ("はい", "いいえ")[j] for a, j in layout),
        ]
    )
    letter = applicability.answer(
        ask, f"single44/{key}/{kind}/{r}", msg, ["A", "B"], seed
    )
    if letter is None:
        return None
    return (dict(layout)[letter] == 0) == (kind == "match")


def learn(ask):
    prior = json.loads(SOURCE.read_text())
    binary.transfer(prior)
    tasks = list(product(cases(), KINDS, range(4)))
    Random("single44").shuffle(tasks)
    answers = {}
    for (key, text, _, seed), kind, r in tasks:
        row = answers.setdefault(key, {k: [None] * 4 for k in KINDS})
        row[kind][r] = ask_one(ask, key, text, seed, kind, r)
    return dict(
        answers=answers, sha256=induction.digest(answers), prior=prior["sha256"]
    )


def compare(answers, arm, i, j, h, kind, r):
    def value(index):
        v, _, x, y, a = deferral.STATES[index]
        pred = x if h == "X" else y
        key = f"table/{index}{h}" if arm == "table" else f"single/{v}{pred}{a}"
        return answers[key][kind][r]

    first, second = value(i), value(j)
    if None in (first, second):
        return None
    if arm == "model":
        return answers[f"combine/{int(first)}{int(second)}"][kind][r]
    return first and second


def replay(answers, histories, arm):
    rows = {}
    for history in histories:
        i, case = history.split("/")
        i = int(i)
        j = deferral.STATES.index((*deferral.STATES[i][:2], *map(int, case)))
        row = {}
        for kind in KINDS:
            row[kind] = {}
            for h in "XY":
                keep = [compare(answers, arm, i, j, h, kind, r) for r in range(4)]
                row[kind][h] = [
                    None if k is None else k == (kind == "match") for k in keep
                ]
        rows[history] = row
    return rows


def paired(rows):
    passed = []
    for key, row in rows.items():
        i, case = key.split("/")
        if case[0] == case[1] or case[0] != case[2]:
            continue
        other = rows[i + "/" + case[:2] + case[1]]
        for r in range(4):
            passed.append(
                all(
                    binary.retained(row[k], k, r) == "X"
                    and binary.retained(other[k], k, r) == "Y"
                    for k in KINDS
                )
            )
    return passed


def transfer(data):
    prior = json.loads(SOURCE.read_text())
    direct = binary.transfer(prior)
    answers = data["answers"]
    if induction.digest(answers) != data["sha256"] or prior["sha256"] != data["prior"]:
        raise ValueError("changed answers")
    accuracy = Counter()
    for key, _, truth, _ in cases():
        accuracy[key.split("/")[0]] += sum(answers[key][k].count(truth) for k in KINDS)
    result = dict(direct=direct, accuracy=accuracy, sha256=data["sha256"])
    wins = {"direct": paired(prior["rows"])}
    for arm in ("single", "table", "model"):
        rows = replay(answers, prior["rows"], arm)
        result[arm] = binary.transfer(dict(rows=rows, sha256=induction.digest(rows)))
        wins[arm] = paired(rows)
    result["paired"] = {}
    for arm in ("direct", "model", "table"):
        pairs = list(zip(wins["single"], wins[arm], strict=True))
        result["paired"][arm] = dict(
            gains=sum(a and not b for a, b in pairs),
            losses=sum(b and not a for a, b in pairs),
        )
    result["advance"] = (
        result["single"]["advance"]
        and (result["single"]["both"]["pairs"] - direct["both"]["pairs"]) / 64 >= 0.1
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
    print(json.dumps(result, sort_keys=True, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
