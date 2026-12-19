"""Transfer only a self-written comparison note after matched practice."""

import argparse
import json
from collections import Counter
from itertools import product
from pathlib import Path
from random import Random

import binary_update
import deferral
import induction
import single_update
from execution import payload
from human_pilot import PROFILE
from memory_action_audit import display, read
from pilot import Ollama, seed_for
from update_format_audit import lines

SOURCE = Path(__file__).parent / "evidence/single44/learn.jsonl"
TRAIN = ("失敗", "成功")
TARGETS = (("欠席", "出席"), ("閉鎖", "開放"), ("杉", "桜"), ("ヌタ", "ホミ"))
ARMS = ("feedback", "practice", "bare")
ORDERS = range(4)


def examples():
    rows = []
    for event in read(SOURCE):
        if "/single/0" not in event["key"]:
            continue
        msg = lines(event)
        x, y = (s.split()[1] for s in msg[:2])
        kind = "一致" if "一致" in msg[2] else "矛盾"
        correct = "はい" if (x == y) == (kind == "一致") else "いいえ"
        rows.append((x, y, kind, display(event)[1], correct))
    if len(rows) != 32:
        raise ValueError("missing practice calls")
    return rows


def note_prompt(rows, arm):
    records = [
        "／".join((*row[:4], row[4] if arm == "feedback" else "不明")) for row in rows
    ]
    return "\n".join(
        [
            "予測と観察結果が一致するか、または矛盾するかを尋ねた練習記録です。",
            "列は予測／観察結果／質問／自分の回答／正答の順です。",
            *records,
            "別の語でも使える判断方法を自分で考えてください。練習の語や具体例を含めず、日本語で100字以内の引継ぎメモだけを書いてください。",
        ]
    )


def clean(text, reason):
    note = " ".join(text.split())
    forbidden = (*TRAIN, *(word for pair in TARGETS for word in pair))
    if reason != "stop" or len(note) > 100 or any(word in note for word in forbidden):
        return ""
    return note


def learn(ask):
    rows = examples()
    notes = {arm: [] for arm in ARMS[:2]}
    for i in ORDERS:
        ordered = Random(f"practice45/{i}").sample(rows, len(rows))
        for arm in ARMS[:2] if i % 2 == 0 else ARMS[1::-1]:
            body = payload(note_prompt(ordered, arm), seed_for("note45", i))
            body["options"].update(num_ctx=2048, num_predict=192)
            notes[arm].append(clean(*ask(f"learn45/{arm}/{i}", body)))
    return dict(notes=notes, sha256=induction.digest(notes))


def collect(ask, unique):
    def record(key, body):
        return ask(key.replace("single44/", "transfer45/", 1), body)

    bank = [[{} for _ in range(len(TARGETS) + 1)] for _ in unique]
    tasks = list(
        product(
            range(len(TARGETS) + 1), range(2), range(2), single_update.KINDS, range(4)
        )
    )
    rng = Random("transfer45")
    rng.shuffle(tasks)
    for v, x, y, kind, r in tasks:
        words = (*TARGETS, TRAIN)[v]
        case = f"single/0{x}{y}"
        text = f"予測 {words[x]}\n観察結果 {words[y]}\n予測は観察結果と"
        seed = seed_for("single44", 0) if words == TRAIN else seed_for("transfer45", v)
        for j in rng.sample(range(len(unique)), len(unique)):
            note = unique[j]
            msg = ("引継ぎメモ " + note + "\n" if note else "") + text
            key = f"{j}/{v}/{x}{y}"
            row = bank[j][v].setdefault(
                case, {k: [None] * 4 for k in single_update.KINDS}
            )
            row[kind][r] = single_update.ask_one(record, key, msg, seed, kind, r)
    return bank


def evaluate(rows, histories):
    success = []
    correct = 0
    for r in range(4):
        hits = [
            values[k][r] == (case[-1] == case[-2])
            for case, values in rows.items()
            for k in single_update.KINDS
        ]
        success.append(all(hits))
        correct += sum(hits)
    decisions = {}
    for key, row in single_update.replay(rows, histories, "single").items():
        items = []
        for r in range(4):
            a, b = (binary_update.retained(row[k], k, r) for k in single_update.KINDS)
            items.append(a if a == b else None)
        decisions[key] = items
    scored = binary_update.raw_scores(decisions)
    return dict(
        correct=correct,
        complete=sum(success),
        **{k: scored[k] for k in ("pairs", "preserve", "ambiguous")},
    ), success


def score(bank, index):
    prior = json.loads(single_update.SOURCE.read_text())
    binary_update.transfer(prior)
    histories = [
        k for k in prior["rows"] if deferral.STATES[int(k.split("/")[0])][0] == 0
    ]
    results = [[evaluate(rows, histories) for rows in panel] for panel in bank]
    summary = {}
    wins = {}
    vocab = {}
    source = {}
    for arm, ids in index.items():
        totals = Counter()
        practice = Counter()
        complete = [0] * len(TARGETS)
        paired = []
        for j in ids:
            practice.update(results[j][-1][0])
            for v, (counts, passed) in enumerate(results[j][:-1]):
                totals.update(counts)
                complete[v] += counts["complete"]
                paired.extend(passed)
        summary[arm] = totals
        source[arm] = practice
        vocab[arm] = complete
        wins[arm] = paired
    differences = {}
    for arm in ARMS[1:]:
        pairs = list(zip(wins["feedback"], wins[arm], strict=True))
        differences[arm] = dict(
            gains=sum(a and not b for a, b in pairs),
            losses=sum(b and not a for a, b in pairs),
        )
    primary = summary["feedback"]["complete"]
    passed = primary / 64 >= 0.8 and all(
        (primary - summary[k]["complete"]) / 64 >= 0.1 for k in ARMS[1:]
    )
    return dict(
        **summary, source=source, vocabulary=vocab, paired=differences, advance=passed
    )


def transfer(ask, archive):
    notes = archive["notes"]
    if induction.digest(notes) != archive["sha256"] or any(
        len(notes[k]) != 4 for k in ARMS[:2]
    ):
        raise ValueError("changed notes")
    unique = list(dict.fromkeys(["", *notes["feedback"], *notes["practice"]]))
    index = {k: [unique.index(n) for n in notes[k]] for k in ARMS[:2]}
    index["bare"] = [0] * 4
    bank = collect(ask, unique)
    return dict(
        **score(bank, index),
        index=index,
        prior=archive["sha256"],
        sha256=induction.digest(bank),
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
    model = None if args.replay else Ollama(args.port, PROFILE[0])
    if model and (model.version, model.runtime) != PROFILE[1:]:
        raise ValueError("model mismatch")
    fn = learn
    if args.phase == "transfer":
        archive = json.loads((args.root / "learn.json").read_text())

        def fn(ask):
            return transfer(ask, archive)

    with (args.root / (args.phase + ".jsonl")).open("r" if args.replay else "x") as log:
        result = induction.record(
            log, model, fn, args.resume.read_text() if args.resume else ""
        )
    print(json.dumps(result, sort_keys=True, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
