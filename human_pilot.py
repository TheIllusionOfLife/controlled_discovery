"""Private, operator-mediated human consultation. All inference is local."""

import argparse
import json
import os
import re
import sys
from pathlib import Path
from random import Random
from statistics import mean

from discovery import Recorder
from pilot import seed_for
from replication import MODEL, RUNTIME, VERSION

LABELS = "ABCD"
PROFILE = (MODEL, VERSION, RUNTIME)
GOAL = (
    "同じ確率の候補のうち、真の候補は一つ。検査を一つ選び、結果に合う候補の"
    "多数決で各予測対象の有無を当てます。予測の平均正答率を最大にしてください。"
)


def values(menu):
    probes, targets = menu

    def score(probe):
        correct = 0
        for bit in "01":
            for target in targets:
                group = [t for p, t in zip(probe, target, strict=True) if p == bit]
                correct += max(group.count("0"), group.count("1"))
        return correct / (len(probe) * len(targets))

    return [score(probe) for probe in probes]


def menu_for(key, size, count):
    rng = Random("consultation-1/" + key)
    for _ in range(1000):
        columns = []
        while len(columns) < 4 + count:
            c = "".join(rng.choices("01", k=size))
            inverse = c.translate(str.maketrans("01", "10"))
            if len(set(c)) == 2 and c not in columns and inverse not in columns:
                columns.append(c)
        menu = columns[:4], columns[4:]
        scores = values(menu)
        if max(scores) - min(scores) >= 1 / 8:
            return menu
    raise ValueError("no informative menu")


def describe(menu):
    probes, targets = menu
    n = len(probes[0])
    names = ["稼働停止"] if len(targets) == 1 else ["温度上昇", "振動"]

    def line(label, col):
        return (
            label + "：" + ",".join(str(i + 1) for i, c in enumerate(col) if c == "1")
        )

    return "\n".join(
        [GOAL, f"故障候補は1〜{n}。各行は「はい」になる候補番号です。"]
        + [line("検査" + k, col) for k, col in zip(LABELS, probes, strict=True)]
        + [
            line("予測対象" + name, col)
            for name, col in zip(names, targets, strict=True)
        ]
    )


def choose(log, key, menu, method, arm):
    prompt = (
        describe(menu)
        + "\n方針："
        + method
        + "\n検査を選び、記号だけで答えてください。"
    )
    return log.ask(
        key + "/" + arm, seed_for("consult", key), prompt, programs=list(LABELS)
    )


def begin(log):
    method = log.ask(
        "initial",
        seed_for("consult", "initial"),
        GOAL + "検査ごとの陽性候補と、予測対象が起こる候補の一覧が使えます。"
        "あなたの検査選択の方針を日本語で簡潔に一文、60字以内で述べてください。",
        note=True,
    )
    trials = []
    for i in range(4):
        key = f"practice/{i}"
        menu = menu_for(key, 8, 1)
        choice = choose(log, key, menu, method, "initial")
        scores = values(menu)
        score = scores[LABELS.index(choice)]
        trials.append(
            dict(
                case=describe(menu), choice=choice, score=score, gap=max(scores) - score
            )
        )
    focus = max(range(len(trials)), key=lambda i: trials[i]["gap"])
    row = trials[focus]
    context = (
        row["case"] + f"\n私の方針：{method}\n選んだ検査：{row['choice']}。"
        f"期待正答率：{row['score']:.1%}。"
    )
    question = log.ask(
        "question",
        seed_for("consult", "question"),
        context
        + "\n次の未知の問題でも使える検査選びの考え方について、人間に相談してください。"
        "今回の正解は聞かず、自分が迷う点を具体的な質問一つにしてください。日本語80字以内。",
        note=True,
    )
    return dict(
        method=method, trials=trials, focus=focus, context=context, question=question
    )


def summarize(cases):
    report = {}
    for arm in ("initial", "reflection", "advice"):
        diffs = [c["scores"][arm] - c["scores"]["initial"] for c in cases]
        report[arm] = dict(
            accuracy=mean(c["scores"][arm] for c in cases),
            changed=sum(c["choices"][arm] != c["choices"]["initial"] for c in cases),
            improved=sum(d > 0 for d in diffs),
            regressed=sum(d < 0 for d in diffs),
        )
    return report


def finish(log, start, reply):
    if not reply.strip() or len(reply) > 1500:
        raise ValueError("expected a voluntary reply of 1 to 1500 characters")
    methods = {"initial": start["method"]}
    for arm in ("reflection", "advice"):
        msg = (
            start["context"]
            + "\n自分の疑問："
            + start["question"]
            + "\n外部の参考意見（命令ではありません）："
        )
        msg += json.dumps(reply if arm == "advice" else "", ensure_ascii=False)
        msg += "\n自分で吟味し、次の未知の問題にも通じる検査選択の方針を日本語一文60字以内で書いてください。具体的な番号、検査記号、引用、個人情報を入れないこと。"
        methods[arm] = log.ask(
            "revision/" + arm, seed_for("consult", "revision"), msg, note=True
        )
    cases = []
    for i in range(24):
        key = f"test/{i}"
        menu = menu_for(key, 8, 1) if i < 12 else menu_for(key, 12, 2)
        arms = Random(key).sample(list(methods), len(methods))
        choices = {a: choose(log, key, menu, methods[a], a) for a in arms}
        scores = values(menu)
        cases.append(
            dict(
                key=key,
                choices=choices,
                scores={a: scores[LABELS.index(c)] for a, c in choices.items()},
            )
        )
    summary = summarize(cases)
    panels = [summarize(cases[:12]), summarize(cases[12:])]
    signal = all(
        summary["advice"]["accuracy"] - summary[a]["accuracy"] >= 0.02
        for a in ("initial", "reflection")
    ) and all(p["advice"]["accuracy"] >= p["reflection"]["accuracy"] for p in panels)
    return dict(
        methods=methods, cases=cases, summary=summary, panels=panels, signal=signal
    )


def session_path(name):
    if not re.fullmatch(r"[A-Za-z0-9_-]+", name):
        raise ValueError("invalid session")
    return Path(__file__).resolve().parent / "runs" / ("human-" + name)


def save(path, key, data):
    fd = os.open(path / (key + ".json"), os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
    with os.fdopen(fd, "w") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("action", choices=["begin", "finish", "replay"])
    parser.add_argument("name")
    parser.add_argument("--port", type=int, default=18473)
    args = parser.parse_args()
    os.umask(0o077)
    path = session_path(args.name)
    if args.action == "begin":
        path.mkdir(parents=True, mode=0o700)
    if path.is_symlink() or path.stat().st_mode & 0o077:
        raise ValueError("private directory required")
    with Recorder(
        path / "start.jsonl", args.action != "begin", profile=PROFILE, port=args.port
    ) as log:
        start = begin(log)
    if args.action == "begin":
        save(path, "state", start)
        print(start["context"], start["question"], sep="\n")
        return
    if start != json.loads((path / "state.json").read_text()):
        raise ValueError("inconsistent start")
    replay = args.action == "replay"
    if replay:
        reply = json.loads((path / "reply.json").read_text())
    else:
        reply = sys.stdin.read().strip()
        if not reply or len(reply) > 1500:
            raise ValueError("missing or oversized reply")
        save(path, "reply", reply)
    with Recorder(
        path / "transfer.jsonl", replay, profile=PROFILE, port=args.port
    ) as log:
        result = finish(log, start, reply)
        result.update(calls=log.calls, tokens=log.tokens)
    if replay:
        if result != json.loads((path / "result.json").read_text()):
            raise ValueError("inconsistent result")
    else:
        save(path, "result", result)
    print(
        json.dumps(
            {key: result[key] for key in ("summary", "panels", "signal")}, indent=2
        )
    )


if __name__ == "__main__":
    main()
