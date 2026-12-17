"""Offline target-aware experiment selection and paired method induction."""

import argparse
import json
from collections import deque
from functools import lru_cache
from itertools import combinations, permutations
from math import sqrt
from pathlib import Path
from random import Random
from statistics import mean

from benchmark import Task, digest, generate, split
from pilot import MODEL, Ollama, contrast, seed_for

ROOT = Path(__file__).resolve().parent
FAMILIES = ("switch", "ball")
PROBES = tuple(range(8))
WEIGHTS = list(range(-3, 4))
FIRST = (0, 0, 0, 0)
WITHIN = (0, -1, 0, 0)


def layout(block):
    orders = list(permutations(range(4)))
    Random(f"channels/{block // 24}").shuffle(orders)
    return orders[block % 24]


def practice(block, episode, index):
    key = seed_for("practice", block, episode, index)
    if episode == 2:
        return generate("test", 2 * key + 1)
    return generate(("exposure", "development")[episode], key)


def held(block, i):
    rng = Random(f"target-study/{block}/{i}")
    inputs = rng.sample(range(16), 16)
    family = FAMILIES[i % 2]
    rows = []
    for _ in range(512):
        if family == "switch":
            selector, a, b = rng.sample([1, 2, 4, 8], 3)
            flip = rng.randrange(2)
            row = "".join(
                str(int(bool(x & (a if x & selector else b))) ^ flip) for x in inputs
            )
        else:
            center = rng.randrange(16)
            radius = rng.choice((1, 2))
            row = "".join(str(int((x ^ center).bit_count() <= radius)) for x in inputs)
        if all(row[:8] != r[:8] and row[8:] != r[8:] for r in rows):
            rows.append(row)
        if len(rows) == 8:
            return Task(family, tuple(rows), rng.randrange(8))
    raise RuntimeError("insufficient distinct laws")


def panel(block):
    return [held(block, i) for i in range(16)]


@lru_cache(maxsize=50000)
def cells(laws, k):
    out = [0] * 4
    for a, b in combinations(laws, 2):
        offset = 2 * int(a[k] != b[k])
        differences = (int(a[8:], 2) ^ int(b[8:], 2)).bit_count()
        out[offset] += 8 - differences
        out[offset + 1] += differences
    return tuple(out)


def hits(laws):
    return sum(max(bits.count("1"), bits.count("0")) for bits in list(zip(*laws))[8:])


def groups(laws, k):
    return [tuple(r for r in laws if r[k] == bit) for bit in "01"]


def reward(laws, k):
    return sum(hits(g) for g in groups(laws, k))


def choose(laws, available, rule):
    def rank(k):
        if rule == "greedy":
            return reward(laws, k)
        if rule == "balanced":
            return split("".join(r[k] for r in laws))
        return sum(a * b for a, b in zip(cells(laws, k), rule, strict=True))

    return max(available, key=rank)


def measure(task, rule, shuffled=False):
    # The policy sees only sensor values computed from its view. Score the real laws.
    view = task.laws
    if shuffled:
        order = Random(str(view)).sample(view, len(view))
        view = tuple(a[:8] + b[8:] for a, b in zip(view, order, strict=True))
    first = choose(view, PROBES, rule)
    available = tuple(k for k in PROBES if k != first)
    total = 0
    for actual, seen in zip(groups(task.laws, first), groups(view, first), strict=True):
        if actual:
            total += reward(actual, choose(seen, available, rule))
    return total / 64


def accuracy(tasks, rule, shuffled=False):
    return mean(measure(t, rule, shuffled) for t in tasks)


def reversal(rule):
    probes = [f"{i:03b}" + "0" * 5 for i in PROBES]
    return int(
        all(
            choose(tuple(p + p[k] * 8 for p in probes), (0, 1), rule) == k
            for k in (0, 1)
        )
    )


def examples(block, episode, source):
    rows = []
    for j in range(2):
        laws = practice(block, episode, source * 2 + j).laws
        for k in PROBES:
            values = cells(laws, k)
            rows.append((tuple(values[i] for i in layout(block)), reward(laws, k)))
    return rows


def render(rows, arm):
    lines = []
    for i, (values, score) in enumerate(rows):
        if arm == "shuffled":
            score = rows[i // 8 * 8 + (i + 1) % 8][1]
        suffix = "" if arm == "blind" else f" reward={score}"
        lines.append(f"{i // 8 + 1} {list(values)}{suffix}")
    return "\n".join(lines)


def prompt(records, notes=""):
    return (
        "Learn to rank possible experiments for accurate predictions on unseen cases. "
        "Each line gives the menu number and four sensor readings in fixed order. "
        "Within a menu higher reward is better. You will face new systems. "
        "Return four integer weights from -3 through 3 in sensor order. "
        "A fixed calculator multiplies each reading by its weight, adds the products "
        "and selects the highest score. Ties select the first.\n" + notes + records
    )


def parse(text):
    w = json.loads(text)
    if (
        not isinstance(w, list)
        or len(w) != 4
        or any(type(i) is not int or i not in WEIGHTS for i in w)
    ):
        raise ValueError("invalid policy")
    return tuple(w)


class Recorder:
    def __init__(self, path, replay, *, profile=None, resume=None, port=18473):
        if resume is not None and (replay or not profile):
            raise ValueError("resume requires live pinned inference")
        self.prefix = deque(
            resume.read_text().splitlines() if resume is not None else []
        )
        self.name, self.version, self.runtime = profile or (
            MODEL,
            json.loads((ROOT / "evidence/v1/config.json").read_text())["model_version"],
            None,
        )
        self.replay = replay
        if not replay:
            self.model = Ollama(port, self.name)
            if self.runtime and self.model.runtime != self.runtime:
                raise ValueError("wrong runtime")
            if self.model.version != self.version:
                raise ValueError("wrong model digest")
        self.file = path.open("r" if replay else "x")
        self.calls = 0
        self.tokens = [0, 0]

    def __enter__(self):
        return self

    def __exit__(self, typ, error, tb):
        with self.file:
            if not error and (self.prefix or (self.replay and self.file.read())):
                raise ValueError("trailing calls")

    def ask(self, key, seed, message, *, note=False, choices=None, programs=None):
        request = dict(key=key, seed=seed, prompt=message, model_version=self.version)
        if self.runtime:
            request["runtime"] = self.runtime
        if note:
            request["mode"] = "note"
        if programs is not None:
            if (
                note
                or choices is not None
                or not programs
                or len(set(programs)) != len(programs)
            ):
                raise ValueError("invalid program request")
            request.update(mode="program", programs=list(programs))
        if choices is not None:
            if note or not choices or len(set(choices)) != len(choices):
                raise ValueError("invalid choice request")
            request.update(mode="choice", choices=list(choices))
        if self.replay or self.prefix:
            row = json.loads(
                self.file.readline() if self.replay else self.prefix.popleft()
            )
            if row.get("mode") != request.get("mode"):
                raise ValueError("response mode mismatch")
            if any(row.get(k) != v for k, v in request.items()):
                raise ValueError("request mismatch")
        elif note or choices is not None:
            text, usage = self.model.call(message, seed, choices)
            row = request | dict(response=text, runtime=self.model.runtime) | usage
        else:
            schema = dict(
                type="array",
                items=dict(type="integer", enum=WEIGHTS),
                minItems=4,
                maxItems=4,
            )
            if programs is not None:
                schema = dict(type="string", enum=list(programs))
            response = self.model.request(
                "chat",
                dict(
                    model=self.name,
                    think=False,
                    stream=False,
                    messages=[dict(role="user", content=message)],
                    format=schema,
                    options=dict(
                        seed=seed,
                        temperature=0 if programs is not None else 0.7,
                        num_ctx=4096,
                        num_predict=32 if programs is not None else 64,
                    ),
                ),
            )
            if (
                response.get("done_reason") != "stop"
                or response["prompt_eval_count"] >= 3900
            ):
                raise RuntimeError("incomplete inference")
            row = request | dict(
                response=json.loads(response["message"]["content"])
                if programs is not None
                else response["message"]["content"],
                runtime=self.model.runtime,
                input_tokens=response["prompt_eval_count"],
                output_tokens=response["eval_count"],
                latency_ns=response["total_duration"],
            )
        if not self.replay:
            print(json.dumps(row), file=self.file, flush=True)
        self.calls += 1
        self.tokens[0] += row["input_tokens"]
        self.tokens[1] += row["output_tokens"]
        if note:
            if not isinstance(row["response"], str) or not row["response"].strip():
                raise ValueError("empty explanation")
            return row["response"].strip()
        if programs is not None:
            if row["response"] not in programs:
                raise ValueError("unknown program")
            return row["response"]
        if choices is not None:
            if row["response"] not in choices:
                raise ValueError("unknown choice")
            return row["response"]
        return parse(row["response"])


def canonical(block, weights):
    return tuple(weights[layout(block).index(i)] for i in range(4))


def compare(a, b):
    if a.keys() != b.keys() or len(a) < 2:
        raise ValueError("unpaired or insufficient blocks")
    result = contrast([a[k] - b[k] for k in sorted(a)])
    critical = {24: 2.069, 48: 2.012}.get(len(a))
    if not critical and result["sd"]:
        raise ValueError("unplanned sample size")
    margin = (critical or 0) * result["sd"] / sqrt(len(a))
    return result | dict(low=result["mean"] - margin, high=result["mean"] + margin)


def reference_check(blocks):
    """Exploratory control only. Penalize within-outcome target disagreement."""
    panels = [panel(b) for b in blocks]
    return {
        label: mean(accuracy(ts, WITHIN, shuffled) for ts in panels)
        for label, shuffled in (("aligned", False), ("shuffled", True))
    }


def discover(log):
    frozen = {}
    for block in range(1200, 1248):
        records = examples(block, 0, 0)
        for arm in Random(block).sample(("real", "blind", "shuffled"), 3):
            w = log.ask(
                f"{block}/{arm}",
                seed_for("method", block),
                prompt(render(records, arm)),
            )
            frozen[block, arm] = canonical(block, w)
    rows = []
    for block in range(1200, 1248):
        tasks = panel(block)
        real = frozen[block, "real"]
        policies = {a: frozen[block, a] for a in ("real", "blind", "shuffled")}
        policies.update(
            first=FIRST, balanced="balanced", greedy="greedy", mismatched=real
        )
        for arm, rule in policies.items():
            family = {
                f: accuracy(
                    [t for t in tasks if t.family == f], rule, arm == "mismatched"
                )
                for f in FAMILIES
            }
            rows.append(
                dict(
                    block=block,
                    arm=arm,
                    rule=rule,
                    accuracy=mean(family.values()),
                    **family,
                    reversal=reversal(rule) if arm != "mismatched" else None,
                )
            )
    arms = {a: [r for r in rows if r["arm"] == a] for a in policies}
    scores = {
        a: {r["block"]: r["accuracy"] for r in group} for a, group in arms.items()
    }
    effects = {
        a: compare(scores["real"], scores[a])
        for a in ("blind", "shuffled", "mismatched")
    }
    summary = {
        a: {
            m: mean(r[m] for r in group)
            for m in ("accuracy", *FAMILIES, "reversal")
            if group[0][m] is not None
        }
        for a, group in arms.items()
    }
    passed = (
        all(
            effects[a]["mean"] >= 0.02 and effects[a]["low"] > 0
            for a in ("blind", "shuffled")
        )
        and all(summary["real"][f] > summary["blind"][f] for f in FAMILIES)
        and summary["real"]["reversal"] >= 0.5
        and effects["mismatched"]["mean"] > 0
    )
    return dict(means=summary, real_minus=effects, passed=passed, rows=rows)


def run(study, *, profile=None):
    parser = argparse.ArgumentParser()
    if isinstance(study, dict):
        parser.add_argument("study", choices=study)
    parser.add_argument("path", type=Path)
    parser.add_argument("--replay", action="store_true")
    if profile:
        parser.add_argument("--port", type=int, default=18473, help="local Ollama port")
        parser.add_argument(
            "--resume",
            type=Path,
            help="validate a stopped run and continue into a new file",
        )
    args = parser.parse_args()
    if isinstance(study, dict):
        study = study[args.study]
    with Recorder(
        args.path,
        args.replay,
        profile=profile,
        port=args.port if profile else 18473,
        resume=args.resume if profile else None,
    ) as log:
        report = study(log)
    print(
        json.dumps(
            dict(
                transcript=digest(args.path.read_text()),
                calls=log.calls,
                tokens=log.tokens,
                **report,
            ),
            indent=2,
        )
    )


if __name__ == "__main__":
    run(discover)
