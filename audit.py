"""Replay all decisions from the recorded transcript, without model access."""

import argparse
import gzip
import json
from collections import Counter, defaultdict
from pathlib import Path
from statistics import mean
from tempfile import TemporaryDirectory

from benchmark import digest
from pilot import Experiment, Ledger, analyze


def paired_changes(before, after):
    if before.keys() != after.keys():
        raise ValueError("unpaired tasks")
    pairs = list(zip(before.values(), (after[k] for k in before), strict=True))
    return dict(
        first=sum(x[0] != y[0] for x, y in pairs),
        either=sum(x != y for x, y in pairs),
        unordered=sum(set(x) != set(y) for x, y in pairs),
        total=len(pairs),
    )


class RecordedCalls:
    def __init__(self, rows):
        self.calls = iter(r for r in rows if r["event"] == "inference")

    def call(self, prompt, seed, choices):
        r = next(self.calls, None)
        if not r or (prompt, seed) != (r["prompt"], r["sampling_seed"]):
            raise ValueError("recording mismatch")
        if choices and r["response"] not in choices:
            raise ValueError("invalid recorded probe")
        return r["response"], {
            k: r[k] for k in ("input_tokens", "output_tokens", "latency_ns")
        }


def summarize(rows, n):
    blocks = [r["measures"] for r in rows if r["event"] == "summary"]
    if len(blocks) != n or not n:
        raise ValueError("missing blocks")
    metrics = {
        arm: {m: mean(b[arm][m] for b in blocks) for m in ("score", "bits")}
        for arm in blocks[0]
    }
    methods = defaultdict(lambda: defaultdict(str))
    answers = defaultdict(dict)
    prompts = defaultdict(dict)
    cost = defaultdict(Counter)
    accepted = Counter()
    families = defaultdict(list)
    for r in rows:
        arm = r["condition"]
        event = r["event"]
        key = r["seed"], r["episode"]
        if arm:
            cost[arm].update(
                {
                    k: r.get(k, 0)
                    for k in (
                        "input_tokens",
                        "output_tokens",
                        "tool_calls",
                        "latency_ns",
                        "cost",
                    )
                }
            )
            cost[arm]["calls"] += int(event == "inference")
        if event == "revision":
            accepted[arm] += int(r["accepted"])
        if event == "inference" and r["role"] in ("advice", "question"):
            store = answers if r["role"] == "advice" else prompts
            store[arm][key] = r["response"]
        if r.get("stage") == "test":
            if event == "commit":
                methods[arm][r["seed"], r["task_id"]] += r["probe"]
            if event == "result":
                families[arm, r["task_family"]].append(r["score"])
    for arm, choices in methods.items():
        metrics[arm].update(
            changed_vs_initial=paired_changes(methods["pre"], choices),
            first_probes=dict(Counter(v[0] for v in choices.values())),
            per_family={f: mean(v) for (a, f), v in families.items() if a == arm},
        )
    ind = metrics["independent"]
    deltas = [b["independent"]["score"] - b["shared"]["score"] for b in blocks]
    gate = (
        mean(deltas) >= 0.05
        and sum(x > 0 for x in deltas) >= 4
        and ind["score"] > max(metrics[a]["score"] for a in ("solo", "facts"))
        and ind["bits"] > metrics["shared"]["bits"]
    )
    return dict(
        metrics=metrics,
        accepted=accepted,
        resource_use=cost,
        followup_gate=gate,
        identical_advice=sum(
            v == answers["shared"][k] for k, v in answers["independent"].items()
        ),
        same_replay_questions=sum(
            v == prompts["replay"][k] for k, v in prompts["independent"].items()
        ),
        independent_vs_shared_choices=paired_changes(
            methods["shared"], methods["independent"]
        ),
    )


def audit(folder):
    config = json.loads((folder / "config.json").read_text())
    for file in ("pilot.py", "benchmark.py"):
        if digest(Path(__file__).with_name(file).read_text()) != config["code"][file]:
            raise ValueError(f"version mismatch: {file}")
    path = folder / "events.jsonl"
    with path.open() if path.exists() else gzip.open(str(path) + ".gz", "rt") as log:
        rows = [json.loads(line) for line in log]
    with TemporaryDirectory() as tmp:
        dest = Path(tmp) / "replay"
        with Ledger(dest, config) as ledger:
            engine = Experiment(RecordedCalls(rows), ledger)
            data = []
            for b in range(config["first"], config["first"] + config["blocks"]):
                data.extend(engine.block(b, config["tasks"]))
        with (dest / "events.jsonl").open() as replay:
            for line, (source, actual) in enumerate(zip(rows, replay, strict=True), 1):
                if source != json.loads(actual):
                    raise ValueError(f"event mismatch at line {line}")
    if json.loads((folder / "results.json").read_text()) != dict(
        trajectories=data, analysis=analyze(data)
    ):
        raise ValueError("paired estimate differs")
    return dict(events=len(rows), **summarize(rows, config["blocks"]))


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("folder", type=Path)
    print(json.dumps(audit(p.parse_args().folder), indent=2))
