"""Induce scoring rules from observed outcomes, freeze, then test with no advice."""

import argparse
import ast
import json
import operator
import re
from pathlib import Path
from random import Random
from statistics import mean

from benchmark import Task, digest, play
from pilot import MODEL, Ollama, contrast, seed_for

ARMS = ("blind", "solo", "shared", "independent")
FAMILIES = ("quadratic", "modular")
BLOCKS = 12
OPS = {ast.Add: operator.add, ast.Sub: operator.sub, ast.Mult: operator.mul}


def compile_rule(expression):
    """Parse a small arithmetic language. No Python evaluation or dynamic access."""
    if len(expression) > 100 or not re.fullmatch(r"[xy0-9absminx()+*, -]+", expression):
        raise ValueError("invalid symbols or length")
    try:
        root = ast.parse(expression.strip(), mode="eval").body
    except SyntaxError as exc:
        raise ValueError("syntax") from exc
    if sum(1 for _ in ast.walk(root)) > 40:
        raise ValueError("oversize rule")

    def build(node):
        match node:
            case ast.Name(id=name) if name in ("x", "y"):
                return lambda x, y: x if name == "x" else y
            case ast.Constant(value=n) if type(n) is int and 0 <= n <= 9:
                return lambda x, y: n
            case ast.UnaryOp(op=ast.USub(), operand=a):
                arg = build(a)
                return lambda x, y: -arg(x, y)
            case ast.BinOp(left=a, op=op, right=b) if type(op) in OPS:
                left, right = build(a), build(b)
                return lambda x, y: OPS[type(op)](left(x, y), right(x, y))
            case ast.Call(func=ast.Name(id="abs"), args=[a], keywords=[]):
                arg = build(a)
                return lambda x, y: abs(arg(x, y))
            case ast.Call(func=ast.Name(id=name), args=[a, b], keywords=[]) if name in (
                "min",
                "max",
            ):
                func = min if name == "min" else max
                left, right = build(a), build(b)
                return lambda x, y: func(left(x, y), right(x, y))
            case _:
                raise ValueError("unsupported operation")

    return build(root)


def packets(block):
    rng = Random(f"practice/{block}")
    left = []
    for n in (2, 4, 6):
        for z in range(n // 2 + 1):
            predictions = "0" * z + "1" * (n - z)
            gain = mean(n - predictions.count(bit) for bit in predictions)
            left.append((z, n - z, round(gain, 4)))
    right = [(y, x, u) for x, y, u in left]
    rng.shuffle(left)
    rng.shuffle(right)
    return (left, right) if block % 2 == 0 else (right, left)


def prompts(block, arm):
    x, y = packets(block)
    own = x + y if arm in ("solo", "blind") else x
    other = y if arm == "independent" else own

    def context(rows):
        values = [
            f"x={a} y={b}" + (f" reward={u}" if arm != "blind" else "")
            for a, b, u in rows
        ]
        return (
            "Choose experiments to identify a hidden law. Among equally likely possible laws, "
            "x predict 0 and y predict 1. Higher reward is better. Learn a rule for ranking future "
            "experiments with the same total number of possible laws in each choice.\n"
            + "\n".join(values)
            + "\n"
        )

    return (
        context(other)
        + "Write one short suggestion on how to rank experiments. Under 25 words.",
        context(own),
    )


def transfer_task(seed):
    """Use opaque, shuffled truth tables from two new structural families."""
    rng = Random(f"procedure-v1/{seed}")
    family = FAMILIES[seed % 2]
    inputs = rng.sample(range(16), 16)
    rows = []
    for _ in range(512):
        if family == "quadratic":
            a, b = rng.sample([1, 2, 4, 8], 2)
            mask = rng.randrange(16)
            flip = rng.randrange(2)
            row = "".join(
                str(int(bool(x & a and x & b)) ^ ((x & mask).bit_count() % 2) ^ flip)
                for x in inputs
            )
        else:
            scale = rng.randrange(1, 17)
            shift = rng.randrange(17)
            row = "".join(str(int((scale * x + shift) % 17 < 8)) for x in inputs)
        if all(row[:8] != old[:8] and row[8:] != old[8:] for old in rows):
            rows.append(row)
        if len(rows) == 8:
            return Task(family, tuple(rows), rng.randrange(8))
    raise RuntimeError("insufficient distinct laws")


def evaluate(expression, tasks):
    try:
        rule = compile_rule(expression)
        valid = True
    except ValueError:
        rule = compile_rule("0")
        valid = False

    def choose(menu):
        return max(menu, key=lambda k: rule(menu[k].count("0"), menu[k].count("1")))

    results = [play(t, choose, lambda _: None) for t in tasks]
    return dict(
        valid=valid,
        score=mean(r["score"] for r in results),
        bits=mean(r["bits"] for r in results),
        families={
            f: mean(
                r["score"] for t, r in zip(tasks, results, strict=True) if t.family == f
            )
            for f in sorted({t.family for t in tasks})
        },
    )


def summarize(rows):
    paired = {}
    for r in rows:
        arms = paired.setdefault(r["block"], {})
        if r["arm"] in arms:
            raise ValueError("duplicate arm")
        arms[r["arm"]] = r
    if not paired or any(set(arms) != set(ARMS) for arms in paired.values()):
        raise ValueError("missing arm")
    summary = {}
    for a, b in (("solo", "blind"), ("independent", "shared"), ("independent", "solo")):
        diff = {
            m: contrast([arms[a][m] - arms[b][m] for arms in paired.values()])
            for m in ("bits", "score")
        }
        diff["followup"] = (
            len(paired) == BLOCKS
            and diff["bits"]["mean"] >= 0.05
            and sum(d > 0 for d in diff["bits"]["paired_deltas"]) >= 9
            and diff["score"]["mean"] > 0
        )
        summary[f"{a}_minus_{b}"] = diff
    return summary


def collect(path, replay, *, version=None, provider=None):
    expected = (
        version
        or json.loads(Path("evidence/v1/config.json").read_text())["model_version"]
    )
    if not replay:
        model = provider or Ollama(18473, MODEL)
        if model.version != expected:
            raise ValueError("model digest changed")
    rules = {}
    with path.open("r" if replay else "x") as file:

        def ask(block, arm, role, prompt):
            seed = seed_for("procedure-v1", block, role)
            request = dict(
                block=block,
                arm=arm,
                role=role,
                prompt=prompt,
                seed=seed,
                model_version=expected,
            )
            if replay:
                row = json.loads(file.readline())
                if any(row[k] != v for k, v in request.items()):
                    raise ValueError("inference request changed")
                return row["response"]
            text, usage = model.call(prompt, seed, None)
            if role == "suggestion" and "truncated_response" in usage:
                raise ValueError("truncated suggestion")
            print(
                json.dumps(request | dict(response=text) | usage), file=file, flush=True
            )
            return text

        for block in range(BLOCKS):
            order = Random(f"arms/{block}").sample(ARMS, len(ARMS))
            for arm in order:
                advice, own = prompts(block, arm)
                tip = ask(block, arm, "suggestion", advice)
                prompt = (
                    own + f"Suggestion: {tip}\n"
                    "Return ONLY a single arithmetic expression for a score to MAXIMIZE. "
                    "Use variables x and y, digits 0 through 9, +, -, *, parentheses, abs, min or max. "
                    "No division. No explanation, assignment, formatting or code fences. Under 100 characters."
                )
                rules[block, arm] = ask(block, arm, "rule", prompt).strip()
        if replay and file.read():
            raise ValueError("trailing records")
    return rules


def study(path, replay, *, version=None, provider=None):
    rules = collect(path, replay, version=version, provider=provider)
    rows = []
    controls = []
    for block in range(BLOCKS):
        tasks = [transfer_task(900000 + 64 * block + i) for i in range(64)]
        for arm in ARMS:
            rule = rules[block, arm]
            rows.append(dict(block=block, arm=arm, rule=rule, **evaluate(rule, tasks)))
        for label, rule in (("first", "0"), ("balanced", "-abs(x-y)")):
            controls.append(dict(block=block, arm=label, **evaluate(rule, tasks)))
    data = rows + controls
    means = {
        arm: {
            k: mean(r[k] for r in data if r["arm"] == arm)
            for k in ("valid", "score", "bits")
        }
        for arm in (*ARMS, "first", "balanced")
    }
    return dict(
        transcript=digest(path.read_text()),
        means=means,
        contrasts=summarize(rows),
        trajectories=rows,
        controls=controls,
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("path", type=Path)
    parser.add_argument("--replay", action="store_true")
    args = parser.parse_args()
    print(json.dumps(study(args.path, args.replay), indent=2))
