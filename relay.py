"""Controlled sensor-choice experiments and local, request-checked replay."""

import argparse
import json
from pathlib import Path
from random import Random
from pilot import Ollama, seed_for
from human_pilot import PROFILE

MODELS = {
    "e4b": (
        "gemma4:e4b",
        "c6eb396dbd5992bbe3f5cdb947e8bbc0ee413d7c17e2beaae69f5d569cf982eb",
    ),
    "26b": PROFILE[:2],
}
FIELDS = ("span", "gain", "delay")
RULES = tuple(
    direction + " " + field for direction in ("highest", "lowest") for field in FIELDS
)
LABELS = "ABC"


def best(table, k):
    values = [row[k % 3] for row in table]
    return LABELS[values.index((max if k < 3 else min)(values))]


def utility(choice, truth):
    return 1 if choice == truth else 0.5


def decode(raw, reason, mode):
    if reason != "stop":
        return None
    if mode == "json":
        try:
            raw = json.loads(raw)
        except ValueError:
            return None
    return (
        raw.strip() if isinstance(raw, str) and raw.strip() in tuple(LABELS) else None
    )


def table_text(table):
    return (
        "sensor "
        + " ".join(FIELDS)
        + "\n"
        + "\n".join(
            a + " " + " ".join(map(str, row))
            for a, row in zip(LABELS, table, strict=True)
        )
    )


def calibration():
    rng = Random("relay.calibration")
    for k in range(6):
        for target in LABELS:
            while True:
                t = list(map(list, zip(*(rng.sample(range(1, 10), 3) for _ in FIELDS))))
                if best(t, k) == target:
                    break
            yield k, t


class Session:
    def __init__(self, file, port=None, prefix=None):
        self.file, self.port, self.prefix = file, port, prefix
        self.models = {}
        self.keys = set()
        self.cost = [0, 0]

    def query(self, model, key, prompt, mode="text", limit=24, seed=0):
        if key in self.keys:
            raise ValueError("duplicate key")
        self.keys.add(key)
        tag, digest = MODELS[model]
        body = dict(
            model=tag,
            stream=False,
            think=False,
            messages=[dict(role="user", content=prompt)],
            options=dict(num_ctx=2048, num_predict=limit, temperature=0, seed=seed),
        )
        if mode == "json":
            body["format"] = dict(type="string", enum=list(LABELS))
        req = dict(key=key, body=body, digest=digest, runtime=PROFILE[2])
        line = self.prefix.readline() if self.prefix else ""
        if self.port is None or line:
            row = json.loads(line or self.file.readline())
            if any(row.get(k) != v for k, v in req.items()):
                raise ValueError("request mismatch")
        else:
            if tag not in self.models:
                self.models[tag] = Ollama(self.port, tag)
            client = self.models[tag]
            if (client.version, client.runtime) != (digest, PROFILE[2]):
                raise ValueError("model mismatch")
            res = client.request("chat", body)
            row = req | dict(
                raw=res["message"]["content"],
                reason=res["done_reason"],
                tokens=[res["prompt_eval_count"], res["eval_count"]],
            )
        if sum(row["tokens"]) >= 2048:
            raise ValueError("check context")
        if self.port is not None:
            print(json.dumps(row, ensure_ascii=False), file=self.file, flush=True)
        self.cost = [x + y for x, y in zip(self.cost, row["tokens"], strict=True)]
        if mode == "note":
            return row["raw"].strip() if row["reason"] == "stop" else ""
        return decode(row["raw"], row["reason"], mode)


def main(run):
    p = argparse.ArgumentParser()
    p.add_argument("path", type=Path)
    p.add_argument("--port", type=int, default=18476)
    mode = p.add_mutually_exclusive_group()
    mode.add_argument("--live", action="store_true")
    mode.add_argument("--resume", type=Path)
    a = p.parse_args()
    live = a.live or a.resume
    with a.path.open("x" if live else "r") as f:
        import io

        prefix = io.StringIO(a.resume.read_text() if a.resume else "")
        session = Session(f, a.port if live else None, prefix)
        result = run(session)
        if prefix.read() or (not live and f.read()):
            raise ValueError("extra calls")
    print(
        json.dumps(
            dict(calls=len(session.keys), tokens=session.cost, result=result),
            indent=2,
            ensure_ascii=False,
        )
    )


def run(s):
    scores = {}
    for model in MODELS:
        for mode in ("text", "json"):
            hits = invalid = 0
            for i, (k, t) in enumerate(calibration()):
                msg = f"Select the sensor with the {RULES[k]}.\n{table_text(t)}\nReturn only its letter A, B or C."
                choice = s.query(
                    model, f"{model}/{mode}/{i}", msg, mode, seed=seed_for("relay", i)
                )
                hits += choice == best(t, k)
                invalid += choice is None
            scores[model + "/" + mode] = dict(
                hits=hits, invalid=invalid, accuracy=0.5 + hits / 36
            )
    return scores


if __name__ == "__main__":
    main(run)
