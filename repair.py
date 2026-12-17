"""Compare a neutral retry and execution diagnostics after the frozen study."""

import argparse
import json
from pathlib import Path
from random import Random
from statistics import mean

from execution import LAYOUTS, calculate, expression, exchange, python_scores
from execution_audit import exact
from human_pilot import PROFILE, menu_for, values
from pilot import Ollama, seed_for


def diagnose(text, layout):
    if text is None:
        return "前回は生成上限に達しました。"
    if not text or len(text) > 240 or "\n" in text:
        return "式だけの一行（最大240文字）ではありません。"
    try:
        calculate(text, dict(zip(layout, (1, 2, 3, 4), strict=True)))
    except ValueError:
        if "sum(" in text:
            return "sum は使用不可です。単一の数値は反復可能な引数ではありません。"
        return "許可された構文と演算で試験実行できません。"
    return None


def revise(data, ask):
    result = {
        name: {arm: list(rules) for arm, rules in data["rules"].items()}
        for name in ("retry", "error")
    }
    for arm, rules in data["rules"].items():
        for i, (layout, text) in enumerate(zip(LAYOUTS, rules, strict=True)):
            error = diagnose(text, layout)
            if error is None:
                continue
            seed = seed_for("repair01", layout)
            for mode in Random(seed).sample(list(result), 2):
                body = expression(data["methods"].get(arm, "指定なし"), layout, seed)
                msg = body["messages"][0]
                msg["content"] += "\n前回の回答：" + json.dumps(
                    text, ensure_ascii=False
                )
                if mode == "error":
                    msg["content"] += "\n実行診断：" + error
                msg["content"] += "\nもう一度回答してください。式のみ一行。"
                response, reason = ask(f"{arm}/{layout}/{mode}", body)
                result[mode][arm][i] = response.strip() if reason == "stop" else None
    return result


def evaluate(rules, menus):
    stats = [python_scores(menu, rules, values(menu)) for menu in menus]
    return dict(
        rules=rules,
        valid=sum(row["valid"] for row in stats),
        accuracy=mean(row["score"] for row in stats),
        optimal=mean(row["optimal"] for row in stats),
        exact_rules=[
            layout for layout, t in zip(LAYOUTS, rules, strict=True) if exact(t, layout)
        ],
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("path", type=Path)
    parser.add_argument("--replay", action="store_true")
    parser.add_argument("--port", type=int, default=18473)
    args = parser.parse_args()
    model = None if args.replay else Ollama(args.port, PROFILE[0])
    if model and (model.version, model.runtime) != PROFILE[1:]:
        raise ValueError("model mismatch")
    data = json.loads(Path("evidence/execution27/evaluation.json").read_text())
    with args.path.open("r" if args.replay else "x") as file:

        def ask(key, body):
            return exchange(file, model, key, body)

        variants = {"original": data["rules"], **revise(data, ask)}
        if args.replay and file.read():
            raise ValueError("trailing calls")
    menus = [
        menu_for(f"repair01/test/{i}", 8, 1)
        if i < 12
        else menu_for(f"repair01/test/{i}", 12, 2)
        for i in range(24)
    ]
    report = {
        name: {arm: evaluate(rules, menus) for arm, rules in arms.items()}
        for name, arms in variants.items()
    }
    print(json.dumps(report, ensure_ascii=False, indent=2))
