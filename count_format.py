"""Post-hoc matched output controls for the repeated coaching audit."""

import argparse
import json
import re
from pathlib import Path
from random import Random

from human_pilot import PROFILE
from pilot import Ollama

ROOT = Path("evidence/coaching26")


def payload(row, equation, enum):
    text = row["prompt"]
    if equation:
        prefix, expression = text.rsplit("答えてください：", 1)
        terms = expression.removesuffix("整数のみ。").split("+")
        text = prefix + "答えてください：\n" + " + ".join(terms) + " = ?\n整数のみ。"
    body = dict(
        model=PROFILE[0],
        think=False,
        stream=False,
        messages=[dict(role="user", content=text)],
        options=dict(seed=row["seed"], temperature=0, num_ctx=4096, num_predict=32),
    )
    if enum:
        body["format"] = dict(type="string", enum=row["programs"])
    return body


def parse(text, reason):
    if reason == "stop" and re.fullmatch(r"[0-9]+", text.strip()):
        return int(text)


def tasks():
    requests = {
        r["key"]: r
        for r in map(json.loads, (ROOT / "gemma.jsonl").read_text().splitlines())
    }
    added = {
        r["key"]: r
        for r in map(json.loads, (ROOT / "count.jsonl").read_text().splitlines())
    }
    result = json.loads((ROOT / "result.json").read_text())
    for row in json.loads((ROOT / "count.json").read_text())["rows"]:
        i, label = row["index"], row["label"]
        raw = requests[f"{result['stream']}/test/{i}/live3/count-{label}"]
        add = added[f"{i}/{label}/add"]
        if (raw["seed"], raw["programs"]) != (add["seed"], add["programs"]):
            raise ValueError("unmatched requests")
        yield row["actual"], raw, add


def run(file, model):
    totals = {}

    def score(stage, value, expected):
        out = totals.setdefault(stage, dict(exact=0, invalid=0, n=0))
        out["n"] += 1
        out["exact"] += int(value == expected)
        out["invalid"] += int(value is None)

    for expected, raw, add in tasks():
        score("raw_enum", int(raw["response"]), expected)
        score("add_enum", int(add["response"]), expected)
        settings = {
            "raw_free": (raw, False, False),
            "add_free": (add, False, False),
            "equation_free": (add, True, False),
            "equation_enum": (add, True, True),
        }
        for name in Random(raw["seed"]).sample(list(settings), len(settings)):
            row, eq, enum = settings[name]
            body = payload(row, eq, enum)
            request = dict(
                key=row["key"] + "/" + name, profile=list(PROFILE), body=body
            )
            if model:
                answer = model.request("chat", body)
                data = request | dict(
                    response=answer["message"]["content"],
                    reason=answer["done_reason"],
                    input_tokens=answer["prompt_eval_count"],
                    output_tokens=answer["eval_count"],
                )
                print(json.dumps(data, ensure_ascii=False), file=file, flush=True)
            else:
                data = json.loads(file.readline())
                if any(data[k] != v for k, v in request.items()):
                    raise ValueError("format replay mismatch")
            text = data["response"]
            if enum and data["reason"] == "stop":
                text = json.loads(text)
                if text not in row["programs"]:
                    raise ValueError("unexpected enum choice")
            score(name, parse(text, data["reason"]), expected)
    if not model and file.read():
        raise ValueError("trailing calls")
    return totals


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("path", type=Path)
    parser.add_argument("--replay", action="store_true")
    parser.add_argument("--port", type=int, default=18473)
    args = parser.parse_args()
    model = None if args.replay else Ollama(args.port, PROFILE[0])
    if model and (model.version, model.runtime) != PROFILE[1:]:
        raise ValueError("model mismatch")
    with args.path.open("r" if args.replay else "x") as f:
        print(json.dumps(run(f, model), indent=2))
