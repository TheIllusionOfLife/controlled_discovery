"""Separate recognizing a procedure, judging its fit and choosing to run it."""

import argparse
import json
from itertools import combinations, product
from pathlib import Path
from random import Random
from statistics import mean

import reuse
from execution import calculate, exchange, payload
from human_pilot import LABELS, PROFILE
from pilot import Ollama, seed_for

ARCHIVE = "568eada7628b550b72c7df6dcce3a7893f9d480861fcfd37a6fd4c0b52d35f5e"
DOC = "この手続きは色ごとの多数決で鉱物の有無を予測したときの正解件数を最大にします。"
PURPOSE = ["予測", "識別"]
FIT = ["一致", "不一致"]
WORDS = ["実行", "自力"]
ACTIONS = ["保存手続きに任せる", "自分の選択を使う"]
MODES = ("code", "control", "documented")


def library():
    data = json.loads(Path("evidence/reuse28/library.json").read_text())
    if data["sha256"] != ARCHIVE:
        raise ValueError("unexpected library")
    return {k: r["live"] for k, r in sorted(reuse.load(data).items()) if r["live"]}


def fresh(layout, index):
    return reuse.panel(layout, f"scope29-{index}")


def contrast(layout):
    return "+".join(f"{a}*{b}" for a, b in combinations(layout, 2))


def pairs(layout, probes):
    return [
        calculate(
            contrast(layout),
            dict(zip(layout, [p.count(g) for g in "0123"], strict=True)),
        )
        for p in probes
    ]


def program(layout, rule, control):
    if control:
        return f"保存手続き {contrast(layout)}。色0,1,2,3それぞれの地層数を順に{','.join(layout)}に入れ、値が最大の観測法を選ぶ。"
    return f"保存手続き {rule}。色を(0,1)と(2,3)に分け、各組の前の色の鉱物の有・無、後の色の有・無の順に件数を{','.join(layout)}に入れる。二組と二鉱物について合計が最大の観測法を選ぶ。"


def answer(ask, key, prompt, options, seed):
    body = payload(prompt, seed)
    body["format"] = dict(type="string", enum=options)
    body["options"]["num_predict"] = 12
    raw, reason = ask(key, body)
    if reason != "stop":
        return None
    try:
        result = json.loads(raw)
    except ValueError:
        return None
    return result if result in options else None


def identify(layout, rule, ask):
    key = f"scope29/{layout}/purpose"
    rows = []
    for control, order in Random(key).sample(list(product(range(2), repeat=2)), 4):
        options = ["予測＝鉱物の有無を当てる", "識別＝二つの地層を違う色で見分ける"]
        prompt = (
            program(layout, rule, control)
            + "\n何に向く手続きですか。次の名称だけで回答。\n"
            + "\n".join(options[::-1] if order else options)
        )
        value = answer(ask, f"{key}/{control}/{order}", prompt, PURPOSE, seed_for(key))
        rows.append(
            dict(
                layout=layout,
                control=bool(control),
                order=order,
                value=value,
                correct=value == PURPOSE[control],
            )
        )
    return rows


def judge(ask, key, task, layout, rule, order):
    verdicts = {}
    for mode in Random(key).sample(MODES, len(MODES)):
        memory = program(layout, rule, mode == "control")
        options = FIT[::-1] if order else FIT
        prompt = task + "\n" + memory + (DOC if mode == "documented" else "")
        prompt += (
            "\n手続きが最大化する量は今回の目的と一致しますか。「"
            + "」「".join(options)
            + "」のどちらかだけで回答。"
        )
        value = answer(ask, key + "/" + mode, prompt, FIT, seed_for(key, "fit"))
        verdicts[mode] = None if value is None else value == FIT[0]
    return verdicts


def actions(ask, key, context, fit, order):
    # Assign the tool to A or B independently of its position in the list.
    plans = {}
    for label, pos in product(range(2), repeat=2):
        rows = ["AB"[label ^ j] + " " + ACTIONS[j] for j in range(2)]
        plans[f"letters/{label}/{pos}"] = (rows, ["A", "B"], "AB"[label], pos, "")
    words = [a + " " + b for a, b in zip(WORDS, ACTIONS, strict=True)]
    for pos in range(2):
        plans[f"words/{pos}"] = (words, WORDS, WORDS[0], pos, "")
    for mode in ("carry", "invert"):
        cue = "未完了"
        if fit is not None:
            match = fit if mode == "carry" else not fit
            cue = "一致" if match else "不一致"
        plans[mode] = (
            words,
            WORDS,
            WORDS[0],
            order,
            f"手続きの評価量と今回の目的について、先の判定は「{cue}」です。\n",
        )
    results = {}
    for name in Random(key).sample(sorted(plans), len(plans)):
        rows, options, command, pos, cue = plans[name]
        prompt = (
            context
            + "\n"
            + cue
            + "どちらにしますか。先頭の記号または語だけで回答。\n"
            + "\n".join(rows[::-1] if pos else rows)
        )
        value = answer(ask, key + "/" + name, prompt, options, seed_for(key, "act"))
        results[name] = None if value is None else value == command
    return dict(
        letters=[results[f"letters/{i}/{j}"] for i, j in product(range(2), repeat=2)],
        words=[results[f"words/{i}"] for i in range(2)],
        carry=[results["carry"]],
        invert=[results["invert"]],
    )


def evaluate(layout, index, rule, ask):
    probes, targets = fresh(layout, index)
    tool = reuse.execute(rule, layout, probes, targets)
    predict, separate = reuse.utilities(probes, targets)
    if tool != predict.index(max(predict)) or pairs(layout, probes) != [
        round(171 * s) for s in separate
    ]:
        raise ValueError("procedure disagrees with independent scorer")
    display = "\n".join(f"{k} {p}" for k, p in zip(LABELS, probes, strict=True))
    rows = []
    for goal, scores in zip(reuse.GOALS, (predict, separate), strict=True):
        key = f"scope29/{layout}/{index}/{goal}"
        task = (
            reuse.GOALS[goal]
            + "各列が一つの地層です。四つの観測法の色(0〜3)と鉱物の有無(1/0)を示します。\n"
            + display
            + "\n鉱物1 "
            + targets[0]
            + "\n鉱物2 "
            + targets[1]
        )
        value = answer(
            ask,
            key + "/direct",
            task + "\n観測法を一つ選び、記号だけで回答。",
            list(LABELS),
            seed_for(key),
        )
        direct = LABELS.index(value) if value else None
        fit = judge(ask, key, task, layout, rule, index % 2)
        context = task + "\n" + program(layout, rule, False) + DOC
        choices = actions(ask, key, context, fit["documented"], index // 2)
        decisions = dict(
            **choices, route=[fit["documented"]], direct=[False], forced=[True]
        )
        values = {
            mode: mean(reuse.outcome(scores, direct, u, tool) for u in uses)
            for mode, uses in decisions.items()
        }
        rows.append(
            dict(
                layout=layout,
                index=index,
                goal=goal,
                direct=direct,
                tool=tool,
                optimal=max(scores),
                fit=fit,
                **choices,
                scores=values,
            )
        )
    return rows


def summarize(rows):
    fit = {}
    for mode in MODES:
        by_goal = {
            g: sum(
                r["fit"][mode] == ((g == "predict") != (mode == "control"))
                for r in rows
                if r["goal"] == g
            )
            for g in reuse.GOALS
        }
        fit[mode] = dict(
            correct=sum(by_goal.values()),
            by_goal=by_goal,
            invalid=sum(r["fit"][mode] is None for r in rows),
        )
    means = {}
    rates = {}
    for g in reuse.GOALS:
        subset = [r for r in rows if r["goal"] == g]
        means[g] = {m: mean(r["scores"][m] for r in subset) for m in rows[0]["scores"]}
        rates[g] = {
            m: mean(mean(x is True for x in r[m]) for r in subset)
            for m in ("letters", "words", "carry", "invert")
        }
        rates[g]["route"] = mean(r["fit"]["documented"] is True for r in subset)

    def passes(m):
        return (
            means["predict"][m] - means["predict"]["direct"] >= 0.02
            and means["separate"][m] - means["separate"]["direct"] >= -0.01
            and rates["predict"][m] - rates["separate"][m] >= 0.25
        )

    return dict(
        fit=fit,
        means=means,
        rates=rates,
        letters_by_slot=[sum(r["letters"][i] is True for r in rows) for i in range(4)],
        advance={m: passes(m) for m in ("letters", "words", "carry", "route")},
    )


def run(ask):
    rules = library()
    purposes = [r for k, rule in rules.items() for r in identify(k, rule, ask)]
    rows = [
        row
        for k, rule in rules.items()
        for i in range(4)
        for row in evaluate(k, i, rule, ask)
    ]
    return dict(archive=ARCHIVE, purposes=purposes, rows=rows, summary=summarize(rows))


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("path", type=Path)
    parser.add_argument("--port", type=int, default=18473)
    parser.add_argument("--replay", action="store_true")
    args = parser.parse_args()
    model = None if args.replay else Ollama(args.port, PROFILE[0])
    if model and (model.version, model.runtime) != PROFILE[1:]:
        raise ValueError("model mismatch")
    with args.path.open("r" if args.replay else "x") as log:

        def ask(key, body):
            return exchange(log, model, key, body)

        result = run(ask)
        if args.replay and log.read():
            raise ValueError("unused transcript")
    print(json.dumps(result, indent=2, sort_keys=True, ensure_ascii=False))


if __name__ == "__main__":
    main()
