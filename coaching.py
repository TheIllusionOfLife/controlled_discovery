"""Repeated live coaching, verified practice and matched solo transfer."""

import argparse
import json
import re
import sys
from pathlib import Path
from statistics import mean

from dialogue import measure
from discovery import Recorder
from human_pilot import GOAL, LABELS, PROFILE, describe, menu_for, values
from pilot import seed_for

ROUNDS = ((8, 1), (12, 1), (12, 2))
FALLBACK = "予測の平均正答率を最大にする検査を選ぶ。"
RULE = (
    "\n未知の問題に持ち越す検査選択の手順だけを日本語一行、八十字以内で書いてください。"
    "数字、検査記号、例題、見出しは入れず、計算方法を具体的に述べてください。"
)


def valid(text):
    return (
        bool(text.strip())
        and len(text) <= 80
        and not re.search(r"[\dA-DＡ-Ｄ\r\n]|例えば", text)
    )


def counts(menu):
    total = len(menu[0][0]) * len(menu[1])
    return [round(s * total) for s in values(menu)]


def grade(menu, choice, forecast):
    actual = counts(menu)
    scores = values(menu)
    index = forecast.index(max(forecast))
    return dict(
        choice=choice,
        forecast=forecast,
        actual=actual,
        exact=sum(a == b for a, b in zip(actual, forecast, strict=True)),
        derived=LABELS[index],
        derived_score=scores[index],
        direct=scores[LABELS.index(choice)],
        optimal=max(scores),
    )


def predict_counts(ask, menu, method):
    total = len(menu[0][0]) * len(menu[1])
    options = list(map(str, range(total + 1)))
    return [
        int(
            ask(
                "count-" + label,
                describe(menu)
                + "\n方針："
                + method
                + f"\n検査{label}を選ぶと、全候補と予測対象を通して計{total}件中何件正解するか。整数のみ。",
                options,
            )
        )
        for label in LABELS
    ]


def method_after(ask, stage, prompt, prior):
    candidate = ask(stage, prompt + RULE)
    return (candidate, True) if valid(candidate) else (prior, False)


def practice(log, coach, arm, stream, i, menus, previous, messages):
    def ask(stage, prompt, options=None):
        kwargs = dict(note=True) if options is None else dict(programs=list(options))
        return log.ask(
            f"{stream}/{arm}/{i}/{stage}", seed_for(stream, i, stage), prompt, **kwargs
        )

    def help_text(prompt):
        if arm == "private":
            return ""
        if arm == "live":
            reply = coach(prompt).strip()
            if not 1 <= len(reply) <= 500:
                raise ValueError("invalid coach response")
            messages.append(reply)
            return reply
        return messages.pop(0)

    opening, exercise = menus
    context = describe(opening) + "\n今の手順：" + previous
    choice = ask("opening", context + "\n検査記号を一つ選んでください。", LABELS)
    context += f"\n選択：{choice}。検査A,B,C,Dの正解数の実測値：{counts(opening)}。"
    question = ask(
        "question",
        context
        + "\n次に手順を改善するため、どこを確認したいですか。具体的な疑問を日本語一文六十字以内で。",
    )
    context += "\nGemmaの質問：" + question
    answer = help_text(context)
    first, used = method_after(
        ask, "provisional", context + "\n助言：" + answer, previous
    )
    problem = describe(exercise) + "\n今回の手順：" + first
    choice = ask("apply", problem + "\n検査記号を一つ選んでください。", LABELS)
    predicted = predict_counts(ask, exercise, first)
    attempt = problem + f"\n選択：{choice}。検査A,B,C,Dの正解数の予想：{predicted}。"
    ready = ask(
        "ready",
        attempt + "\n自分の予想が全て正しいと思えばREADY、疑問があればCHECKを選択。",
        ["READY", "CHECK"],
    )
    performance = grade(exercise, choice, predicted)
    attempt += f"\n自己判定：{ready}。正解数の実測値：{performance['actual']}。"
    review = help_text(attempt)
    final, accepted = method_after(ask, "update", attempt + "\n講評：" + review, first)
    return dict(
        previous=previous,
        question=question,
        answer=answer,
        provisional=first,
        used=used,
        attempt=performance,
        ready=ready,
        review=review,
        method=final,
        accepted=accepted,
    )


def train(log, coach, stream):
    candidate = log.ask(
        stream + "/start",
        seed_for(stream, "start"),
        GOAL + "各検査で陽性の候補と、予測対象が起きる候補の一覧が使えます。" + RULE,
        note=True,
    )
    initial = candidate if valid(candidate) else FALLBACK
    methods = {"initial": initial}
    rounds = []
    for i, (size, n) in enumerate(ROUNDS, 1):
        menus = [menu_for(f"{stream}/train/{i}/{j}", size, n) for j in (0, 1)]
        row = {}
        messages = []
        for arm in ("live", "private", "reset") if i == 3 else ("live", "private"):
            previous = methods.get(f"{arm}{i - 1}", initial)
            result = practice(log, coach, arm, stream, i, menus, previous, messages)
            row[arm] = result
            methods[arm if arm == "reset" else f"{arm}{i}"] = result["method"]
        rounds.append(row)
    return dict(methods=methods, rounds=rounds, initial_accepted=valid(candidate))


def gates(means):
    def better(arm):
        return means["live3"] - means[arm] >= 0.02

    passed = better("initial") and better("private3")
    return dict(
        coaching=passed, accumulation=passed and better("live1") and better("reset")
    )


def audit(log, stream, methods, cases):
    rows = []
    for i in (*range(6), *range(12, 18)):
        key = cases[i]["key"]
        menu = menu_for(key, 8, 1) if i < 12 else menu_for(key, 12, 2)
        row = {}
        for arm in ("initial", "private3", "live3"):

            def ask(stage, msg, opts):
                return log.ask(
                    f"{key}/{arm}/{stage}",
                    seed_for(stream, i, stage),
                    msg,
                    programs=opts,
                )

            forecasts = predict_counts(ask, menu, methods[arm])
            row[arm] = grade(menu, cases[i]["choices"][arm], forecasts)
        rows.append(row)
    summary = {
        arm: dict(
            exact=sum(r[arm]["exact"] for r in rows),
            derived=mean(r[arm]["derived_score"] for r in rows),
            direct=mean(r[arm]["direct"] for r in rows),
            consistent=sum(r[arm]["choice"] == r[arm]["derived"] for r in rows),
        )
        for arm in rows[0]
    }
    return dict(rows=rows, summary=summary)


def study(log, coach, stream):
    history = train(log, coach, stream)
    methods = history["methods"]
    cases = measure(log, methods, stream)
    means = {arm: mean(row["scores"][arm] for row in cases) for arm in methods}
    check = audit(log, stream, methods, cases)
    return dict(
        stream=stream,
        history=history,
        cases=cases,
        means=means,
        gates=gates(means),
        audit=check,
        calls=log.calls,
        tokens=log.tokens,
    )


def main(runner=study):
    parser = argparse.ArgumentParser()
    parser.add_argument("directory", type=Path)
    parser.add_argument("--stream", default="cycles01")
    parser.add_argument("--port", type=int, default=18473)
    modes = parser.add_mutually_exclusive_group()
    modes.add_argument("--resume", type=Path)
    modes.add_argument("--replay", action="store_true")
    args = parser.parse_args()
    root = args.directory
    if not args.replay:
        root.mkdir(parents=True)
    prior = args.resume or (root if args.replay else None)
    replies = iter((prior / "coach.jsonl").read_text().splitlines() if prior else ())
    with (root / "coach.jsonl").open("r" if args.replay else "x") as file:

        def coach(prompt):
            old = next(replies, None)
            if old is not None:
                saved = json.loads(old)
                if saved["prompt"] != prompt:
                    raise ValueError("coach prompt mismatch")
                reply = saved["reply"]
            else:
                if args.replay:
                    raise ValueError("missing coach turn")
                print(prompt + "\nCodex>", file=sys.stderr, flush=True)
                reply = input().strip()
            if not args.replay:
                print(
                    json.dumps(dict(prompt=prompt, reply=reply), ensure_ascii=False),
                    file=file,
                    flush=True,
                )
            return reply

        with Recorder(
            root / "gemma.jsonl",
            args.replay,
            profile=PROFILE,
            port=args.port,
            resume=args.resume / "gemma.jsonl" if args.resume else None,
        ) as log:
            result = runner(log, coach, args.stream)
        if next(replies, None) is not None:
            raise ValueError("trailing coach turn")
    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
