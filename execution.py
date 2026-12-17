"""Matched experiment selection with text, count tables and a restricted arithmetic interpreter."""

import argparse
import ast
import json
import io
import math
import operator
import re
import sys
from pathlib import Path
from random import Random
from statistics import mean

import coaching
from human_pilot import GOAL, LABELS, PROFILE, describe, menu_for, values
from pilot import Ollama, seed_for

LAYOUTS = tuple(s[i:] + s[:i] for s in ("abcd", "dcba") for i in range(4))
MODES = ("enum", "free", "table", "python")
OPS = {
    ast.Add: operator.add,
    ast.Sub: operator.sub,
    ast.Mult: operator.mul,
    ast.Div: operator.truediv,
}
FUNCTIONS = {"max": max, "min": min, "abs": abs}


def calculate(text, env):
    if len(text) > 240 or "\n" in text:
        raise ValueError("not one short expression")

    def visit(node):
        if isinstance(node, ast.Name) and node.id in env:
            return env[node.id]
        if (
            isinstance(node, ast.Constant)
            and type(node.value) in (int, float)
            and abs(node.value) <= 1000
        ):
            return node.value
        if isinstance(node, ast.UnaryOp) and isinstance(node.op, ast.USub):
            return -visit(node.operand)
        if isinstance(node, ast.BinOp) and type(node.op) in OPS:
            return OPS[type(node.op)](visit(node.left), visit(node.right))
        if (
            isinstance(node, ast.Call)
            and isinstance(node.func, ast.Name)
            and not node.keywords
            and node.func.id in FUNCTIONS
        ):
            return FUNCTIONS[node.func.id](*(visit(a) for a in node.args))
        raise ValueError("unsupported syntax")

    try:
        root = ast.parse(text, mode="eval")
        if sum(1 for _ in ast.walk(root)) > 80:
            raise ValueError("too large")
        result = visit(root.body)
        if not math.isfinite(result) or abs(result) > 1e12:
            raise ValueError("out of range")
        return result
    except (SyntaxError, ArithmeticError, TypeError) as exc:
        raise ValueError("invalid arithmetic") from exc


def apply_rule(text, menu, layout):
    if not text:
        return None

    def score(probe, target):
        pairs = list(zip(probe, target, strict=True))
        cells = [pairs.count((p, t)) for p in "10" for t in "10"]
        return calculate(text, dict(zip(layout, cells, strict=True)))

    try:
        return [sum(score(p, t) for t in menu[1]) for p in menu[0]]
    except ValueError:
        return None


def payload(msg, seed):
    return dict(
        model=PROFILE[0],
        think=False,
        stream=False,
        messages=[dict(role="user", content=msg)],
        options=dict(temperature=0, num_ctx=4096, num_predict=384, seed=seed),
    )


def request(menu, method, mode, seed):
    msg = describe(menu) + "\n方針：" + method
    if mode == "table":
        msg += "\n各検査の予想正解件数を整数で記入してから検査を選んでください。回答は次の二行だけ。nは件数、Xは検査記号。\nA=n B=n C=n D=n\n選択：X"
    else:
        msg += "\n検査を選び、記号だけで答えてください。"
    body = payload(msg, seed)
    if mode == "enum":
        body["format"] = dict(type="string", enum=list(LABELS))
    return body


def read_choice(mode, text, reason):
    if reason != "stop":
        return None
    value = text.strip()
    if mode == "enum":
        try:
            value = json.loads(value)
        except ValueError:
            return None
    if mode == "table":
        m = re.fullmatch(r"選択\s*[:：]\s*([ABCD])", value.split("\n")[-1].strip())
        return m[1] if m else None
    return value if value in list(LABELS) else None


def read_counts(text, limit):
    match = re.fullmatch(
        r"A=(\d+)\s+B=(\d+)\s+C=(\d+)\s+D=(\d+)", text.strip().split("\n")[0]
    )
    if match:
        nums = list(map(int, match.groups()))
        if max(nums) <= limit:
            return nums


def expression(method, layout, seed):
    a, b, c, d = layout
    msg = (
        GOAL
        + "\n方針："
        + method
        + f"\n一検査・一予測対象の四つの件数です。{a}=陽性かつ対象あり、{b}=陽性かつ対象なし、"
        f"{c}=陰性かつ対象あり、{d}=陰性かつ対象なし。"
        "検査を評価するPythonの数式を一つ書いてください。全対象分の式の値を合計して最大の検査を選びます。"
        "使えるのは変数a,b,c,d、数値、四則演算、括弧、min、max、absのみ。代入、説明、コード枠は禁止。式のみ一行。"
    )
    return payload(msg, seed)


def freeze(ask, methods, stream):
    rules = {arm: [] for arm in (*methods, "blank")}
    for layout in LAYOUTS:
        seed = seed_for(stream, layout)
        for arm in Random(seed).sample(list(rules), len(rules)):
            body = expression(methods.get(arm, "指定なし"), layout, seed)
            text, reason = ask(f"expression/{arm}/{layout}", body)
            rules[arm].append(text.strip() if reason == "stop" else None)
    return rules


def python_scores(menu, rules, scores):
    rows = []
    for layout, text in zip(LAYOUTS, rules, strict=True):
        vals = apply_rule(text, menu, layout)
        indices = (
            list(range(4))
            if vals is None
            else [i for i, x in enumerate(vals) if x == max(vals)]
        )
        rows.append(
            dict(
                values=vals,
                score=mean(scores[i] for i in indices),
                optimal=mean(int(scores[i] == max(scores)) for i in indices),
            )
        )
    return dict(
        score=mean(r["score"] for r in rows),
        optimal=mean(r["optimal"] for r in rows),
        valid=sum(r["values"] is not None for r in rows),
        layouts=rows,
    )


def run(ask, methods, stream, n, rotate=False):
    rules = freeze(ask, methods, stream)
    cases = []
    for i in range(n):
        key = f"{stream}/test/{i}"
        seed = seed_for("consult", key)
        menu = menu_for(key, 8, 1) if i < n // 2 else menu_for(key, 12, 2)
        scores = values(menu)
        total = len(menu[0][0]) * len(menu[1])
        uniform = mean(scores)
        arms = {a: {"python": python_scores(menu, r, scores)} for a, r in rules.items()}
        jobs = [(a, m, 0) for a in methods for m in MODES[:-1]]
        if rotate:
            jobs.extend((a, m, 1) for a in methods for m in ("enum", "free"))
        for arm, mode, shift in Random(seed).sample(jobs, len(jobs)):
            name = mode + ("_rotated" if shift else "")
            probes, targets = menu
            shown = probes[shift:] + probes[:shift], targets
            body = request(shown, methods[arm], mode, seed)
            text, reason = ask(f"{key}/{arm}/{name}", body)
            choice = read_choice(mode, text, reason)
            index = (LABELS.index(choice) + shift) % 4 if choice else None
            score = scores[index] if choice else uniform
            optimal = (
                int(score == max(scores)) if choice else scores.count(max(scores)) / 4
            )
            row = dict(
                choice=choice,
                index=index,
                valid=int(choice is not None),
                score=score,
                optimal=optimal,
            )
            if mode == "table":
                row["counts"] = read_counts(text, total) if reason == "stop" else None
            arms[arm][name] = row
        cases.append(
            dict(
                key=key,
                arms=arms,
                uniform=uniform,
                optimal=max(scores),
                actual=[round(s * total) for s in scores],
            )
        )
    summary = {}
    for arm, results in cases[0]["arms"].items():
        summary[arm] = {}
        for name in sorted(results):
            rows = [case["arms"][arm][name] for case in cases]
            summary[arm][name] = dict(
                accuracy=mean(r["score"] for r in rows),
                valid=sum(r["valid"] for r in rows),
                optimal=mean(r["optimal"] for r in rows),
            )
    return dict(
        stream=stream, methods=methods, rules=rules, summary=summary, cases=cases
    )


def exchange(file, model, key, body, prefix=None):
    request = dict(key=key, profile=list(PROFILE), body=body)
    saved = prefix.readline() if prefix else ""
    if model is None or saved:
        row = json.loads(saved or file.readline())
        if any(row.get(k) != v for k, v in request.items()):
            raise ValueError("request mismatch")
        if saved:
            if not saved.endswith("\n"):
                raise ValueError("incomplete transcript line")
            print(saved, file=file, end="", flush=True)
    else:
        result = model.request("chat", body)
        row = request | dict(
            response=result["message"]["content"],
            reason=result["done_reason"],
            input_tokens=result["prompt_eval_count"],
            output_tokens=result["eval_count"],
        )
        print(json.dumps(row, ensure_ascii=False), file=file, flush=True)
    return row["response"], row["reason"]


def exposure(log, coach, stream):
    if stream == "cycles01":
        raise ValueError("choose a fresh training stream")
    return dict(
        stream=stream,
        history=coaching.train(log, coach, stream),
        calls=log.calls,
        tokens=log.tokens,
    )


def main():
    if sys.argv[1:2] == ["train"]:
        sys.argv.pop(1)
        coaching.main(exposure)
        return
    parser = argparse.ArgumentParser()
    parser.add_argument("path", type=Path)
    parser.add_argument("--training", type=Path)
    parser.add_argument("--port", type=int, default=18473)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--replay", action="store_true")
    mode.add_argument("--resume", type=Path)
    args = parser.parse_args()
    history = json.loads(
        (args.training or Path("evidence/coaching26/result.json")).read_text()
    )["history"]
    arms = ("initial", "private3", "live3", "reset") if args.training else ("live3",)
    methods = {a: history["methods"][a] for a in arms}
    model = None if args.replay else Ollama(args.port, PROFILE[0])
    if model and (model.version, model.runtime) != PROFILE[1:]:
        raise ValueError("model mismatch")
    prefix = io.StringIO(args.resume.read_text() if args.resume else "")
    with args.path.open("r" if args.replay else "x") as file:

        def ask(key, body):
            return exchange(file, model, key, body, prefix)

        result = (
            run(ask, methods, "modeeval01", 24)
            if args.training
            else run(ask, methods, "modecal01", 12, True)
        )
        if prefix.read() or (args.replay and file.read()):
            raise ValueError("trailing calls")
    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
