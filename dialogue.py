"""A live Codex coach on stdin, a local Gemma learner and offline replay."""

import argparse
import json
import sys
from pathlib import Path
from random import Random
from statistics import mean

from discovery import Recorder
from human_pilot import GOAL, LABELS, PROFILE, choose, describe, menu_for, values
from pilot import seed_for

LIMIT = 3


def consult(log, coach, stream):
    def note(arm, turn, stage, prompt):
        return log.ask(
            f"{arm}/{turn}/{stage}", seed_for(stream, turn, stage), prompt, note=True
        )

    initial = note(
        "start",
        0,
        "method",
        GOAL + "検査ごとの陽性候補と、予測対象が起こる候補の一覧が使えます。"
        "検査を選ぶ方針を日本語で簡潔に一文、60字以内で述べてください。",
    )
    trials = []
    for i in range(4):
        key = f"{stream}/practice/{i}"
        menu = menu_for(key, 8, 1)
        choice = choose(log, key, menu, initial, "initial")
        scores = values(menu)
        score = scores[LABELS.index(choice)]
        trials.append(
            dict(
                case=describe(menu), choice=choice, score=score, gap=max(scores) - score
            )
        )
    focus = max(trials, key=lambda t: t["gap"])
    context = (
        focus["case"]
        + f"\n最初の方針：{initial}\n検査{focus['choice']}を選び、期待正答率は{focus['score']:.1%}でした。"
    )
    question = note(
        "start",
        0,
        "question",
        context
        + "\n他の問題でも使える検査選びの考え方について、別のAIであるCodexに相談してください。"
        "自分が迷っている点を一つ、具体的な質問にしてください。日本語80字以内。",
    )
    base = context + "\nGemmaの質問：" + question
    histories = dict(private=base, single=base, dialogue=base)
    methods = {"initial": initial}
    turns = []
    stop = "cap"
    for turn in range(1, LIMIT + 1):
        if turn > 1:
            for arm in histories:
                action = (
                    "前の説明の曖昧な点や自分が適用に迷う点について、Codexに追加で一つ質問してください。"
                    if arm == "dialogue"
                    else "自分の方針について自分で確認すべき点を一つ挙げてください。"
                )
                thought = note(
                    arm,
                    turn,
                    "question",
                    histories[arm] + "\n" + action + "日本語80字以内。",
                )
                histories[arm] += "\nGemmaの質問：" + thought
                if arm == "dialogue":
                    question = thought
        reply = coach(histories["dialogue"]).strip()
        if not 1 <= len(reply) <= 500:
            raise ValueError("expected one coach reply of 1 to 500 characters")
        for arm in ("dialogue", "private", "single"):
            if turn == 1 and arm == "single":
                histories[arm] = histories["dialogue"]
                methods[arm] = methods["dialogue"]
                continue
            if arm == "dialogue":
                histories[arm] += "\nCodexの返答：" + reply
            method = note(
                arm,
                turn,
                "method",
                histories[arm]
                + "\n自分で吟味し、未知の問題にも使える検査の選び方を自分の言葉で説明してください。"
                "検査記号や候補番号を使わず、具体的な計算手順を日本語100字以内で。",
            )
            methods[arm] = method
            histories[arm] += "\nGemmaの現時点の方針：" + method
        turns.append(dict(question=question, reply=reply, method=methods["dialogue"]))
        if turn < LIMIT:
            decision = log.ask(
                f"dialogue/{turn}/decision",
                seed_for(stream, turn, "decision"),
                histories["dialogue"] + "\nここで対話を終えるか自分で決めてください。"
                "一人で新しい問題を解けそうならSTOP、追加で確認したい疑問があればASKを選んでください。",
                programs=["ASK", "STOP"],
            )
            if decision == "STOP":
                stop = "model"
                break
    return dict(trials=trials, context=context, turns=turns, stop=stop, methods=methods)


def measure(log, methods, stream):
    cases = []
    for i in range(24):
        key = f"{stream}/test/{i}"
        menu = menu_for(key, 8, 1) if i < 12 else menu_for(key, 12, 2)
        answers = {}
        choices = {}
        for arm in Random(key).sample(list(methods), len(methods)):
            method = methods[arm]
            if method not in answers:
                answers[method] = choose(log, key, menu, method, arm)
            choices[arm] = answers[method]
        scores = values(menu)
        cases.append(
            dict(
                key=key,
                choices=choices,
                scores={arm: scores[LABELS.index(c)] for arm, c in choices.items()},
                optimal=max(scores),
                random=mean(scores),
            )
        )

    return cases


def format_check(log, previous):
    """Post-hoc check of the explicit summary in one nonconforming revision."""
    _, separator, rule = previous["methods"]["private"].partition("手順のまとめ：")
    if not separator or not rule.strip():
        raise ValueError("missing method summary")
    cases = measure(log, {"private": rule.strip()}, previous["stream"])
    return dict(
        cases=cases,
        accuracy=mean(c["scores"]["private"] for c in cases),
        calls=log.calls,
        tokens=log.tokens,
    )


def evaluate(log, methods, stream):
    cases = measure(log, methods, stream)

    def summarize(rows):
        return {
            a: dict(
                accuracy=mean(c["scores"][a] for c in rows),
                changed=sum(c["choices"][a] != c["choices"]["initial"] for c in rows),
                optimal=sum(c["scores"][a] == c["optimal"] for c in rows),
            )
            for a in methods
        }

    summary = summarize(cases)
    panels = [summarize(cases[:12]), summarize(cases[12:])]
    signal = all(
        summary["dialogue"]["accuracy"] - summary[a]["accuracy"] >= 0.02
        for a in ("initial", "private")
    ) and all(p["dialogue"]["accuracy"] >= p["private"]["accuracy"] for p in panels)
    return dict(cases=cases, summary=summary, panels=panels, signal=signal)


def run(log, coach, stream):
    session = consult(log, coach, stream)
    evaluation = evaluate(log, session["methods"], stream)
    summary = evaluation["summary"]
    followup = (
        len(session["turns"]) >= 2
        and summary["dialogue"]["accuracy"] - summary["single"]["accuracy"] >= 0.02
    )
    return dict(
        stream=stream,
        session=session,
        evaluation=evaluation,
        followup=followup,
        calls=log.calls,
        tokens=log.tokens,
    )


def teachback(log, coach, method, stream):
    prompt = (
        GOAL
        + "\n前回あなたが残した方針："
        + method
        + "\nCodexからの確認問題です。8候補のうち停止するのは1,2,3,4です。"
        "検査Aの陽性は1だけ、検査Bの陽性は1,2,3,5です。どちらを選びますか？"
        "各検査の計算を足し算で示し、選択理由を日本語80字以内で答えてください。"
    )
    attempt = log.ask("work", seed_for(stream, "work"), prompt, note=True)
    shared = prompt + "\nGemmaの回答：" + attempt
    feedback = coach(shared).strip()
    if not 1 <= len(feedback) <= 500:
        raise ValueError("invalid feedback")
    methods = {"initial": method}
    for arm in ("private", "dialogue"):
        message = (
            shared + "\nCodexのコメント：" + (feedback if arm == "dialogue" else "")
        )
        methods[arm] = log.ask(
            arm,
            seed_for(stream, "update"),
            message
            + "\n自分で検算し、次の問題にも使える手順を、具体的な候補番号や検査記号なしで日本語100字以内にまとめ直してください。",
            note=True,
        )
    evaluation = evaluate(log, methods, stream)
    return dict(
        stream=stream,
        attempt=attempt,
        feedback=feedback,
        methods=methods,
        evaluation=evaluation,
        calls=log.calls,
        tokens=log.tokens,
    )


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("directory", type=Path)
    parser.add_argument("--stream", default="exchange01")
    checks = parser.add_mutually_exclusive_group()
    checks.add_argument("--teach-from", type=Path)
    checks.add_argument("--format-check", type=Path)
    parser.add_argument("--port", type=int, default=18473)
    parser.add_argument("--replay", action="store_true")
    args = parser.parse_args()
    root = args.directory
    if not args.replay:
        root.mkdir(parents=True)
    if args.format_check:
        with Recorder(
            root / "gemma.jsonl", args.replay, profile=PROFILE, port=args.port
        ) as log:
            result = format_check(log, json.loads(args.format_check.read_text()))
        print(json.dumps(result, ensure_ascii=False, indent=2))
        return
    with (root / "coach.jsonl").open("r" if args.replay else "x") as file:

        def coach(prompt):
            if args.replay:
                row = json.loads(file.readline())
                if row["prompt"] != prompt:
                    raise ValueError("coach context mismatch")
                return row["reply"]
            print(prompt + "\nCodex>", file=sys.stderr, flush=True)
            reply = input().strip()
            print(
                json.dumps(dict(prompt=prompt, reply=reply), ensure_ascii=False),
                file=file,
                flush=True,
            )
            return reply

        with Recorder(
            root / "gemma.jsonl", args.replay, profile=PROFILE, port=args.port
        ) as log:
            if args.teach_from:
                previous = json.loads(args.teach_from.read_text())
                if previous["stream"] == args.stream:
                    raise ValueError("teach-back needs a fresh stream")
                method = previous["session"]["methods"]["dialogue"]
                result = teachback(log, coach, method, args.stream)
            else:
                result = run(log, coach, args.stream)
        if args.replay and file.read():
            raise ValueError("trailing coach replies")
    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
