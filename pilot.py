"""Controlled transfer experiment. Standard library only."""

import argparse
import json
import math
import random
import sqlite3
import statistics as stats
from dataclasses import dataclass
from http.client import HTTPConnection
from pathlib import Path

from benchmark import digest, generate, play, split

ARMS = ("solo", "reset", "shared", "independent", "replay")
BASE = "Choose experiments to maximize final prediction accuracy."
MODEL = "gemma4:e4b"


def history(block, episode, arm):
    rng = random.Random(f"history/{block}/{episode}")
    x, y = rng.sample(range(2**40), 2)
    return x, x if arm == "shared" else y


@dataclass
class Evidence:
    focal: list
    peer: list

    def context(self, arm):
        if arm == "reset":
            return "No prior observations."
        traces = self.peer + self.focal if arm == "solo" else self.peer
        return "\n".join(traces)


def query_prompt(menu, method):
    return (
        "Identify a hidden binary rule. Each letter is a possible experiment. "
        "Each digit after it is one surviving equally likely rule's predicted result, in the same order across letters. "
        "Observing the result removes inconsistent rules. You get two experiments total, then majority vote predicts unseen cases. "
        f"Experiments left: {len(menu) - 6}. Return one available letter.\n"
        f"Field notes: {method}\n" + " ".join(k + ":" + v for k, v in menu.items())
    )


def validate(role, text):
    if not isinstance(text, str) or not text.strip() or len(text) > 600:
        raise ValueError(f"invalid {role}: {text!r}")
    return text.strip()


class Ledger:
    def __init__(self, folder, config):
        folder.mkdir(parents=True, exist_ok=False)
        self.folder = folder
        (folder / "config.json").write_text(json.dumps(config, indent=2))
        self.file = (folder / "events.jsonl").open("x")
        self.db = sqlite3.connect(folder / "lineage.sqlite")
        self.db.execute(
            "CREATE TABLE policies(seed INTEGER, arm TEXT, version TEXT, method TEXT, PRIMARY KEY(seed,arm))"
        )
        self.base = {k: config[k] for k in ("run_id", "model_version")}
        self.ctx = {}
        self.sealed = set()

    def __enter__(self):
        return self

    def __exit__(self, typ, error, tb):
        if error:
            self.emit(event="failure", status="failed", error=str(error))
        self.db.close()
        self.file.close()

    def emit(self, **fields):
        record = dict(
            condition=None,
            seed=None,
            episode=None,
            task_family=None,
            task_id=None,
            policy_version=None,
            input_tokens=0,
            output_tokens=0,
            tool_calls=0,
            cost=0,
            external_interactions=0,
            score=None,
            status="ok",
        )
        record.update(self.base | self.ctx | fields)
        self.file.write(json.dumps(record, ensure_ascii=False) + "\n")
        self.file.flush()

    def freeze(self, block, arm, method):
        if block in self.sealed:
            raise RuntimeError("already sealed")
        with self.db:
            self.db.execute(
                "INSERT INTO policies VALUES(?,?,?,?)",
                (block, arm, digest(method), method),
            )
        self.emit(
            event="freeze",
            condition=arm,
            seed=block,
            policy_version=digest(method),
            method=method,
        )

    def seal(self, block):
        methods = dict(
            self.db.execute("SELECT arm, method FROM policies WHERE seed=?", (block,))
        )
        if set(methods) != set(ARMS):
            raise RuntimeError("incomplete block")
        self.sealed.add(block)
        self.emit(event="seal", seed=block)
        return methods


def contrast(values):
    wins = sum(x > 0 for x in values)
    n = sum(x != 0 for x in values)
    p = min(1, 2 * sum(math.comb(n, k) for k in range(min(wins, n - wins) + 1)) / 2**n)
    return dict(
        mean=stats.mean(values),
        sd=stats.stdev(values) if len(values) > 1 else None,
        sign_p=p,
        paired_deltas=values,
    )


def analyze(data):
    blocks = {}
    for row in data:
        block = blocks.setdefault(row["seed"], {})
        if row["condition"] in block:
            raise ValueError("duplicate trajectory")
        block[row["condition"]] = row["post"] - row["pre"]
    if not blocks or any(set(b) != set(ARMS) for b in blocks.values()):
        raise ValueError("incomplete trajectories")
    comparisons = {
        a: contrast([b["independent"] - b[a] for b in blocks.values()])
        for a in ARMS
        if a != "independent"
    }
    return dict(
        n=len(blocks), primary=comparisons["shared"], independent_minus=comparisons
    )


class Ollama:
    def __init__(self, port, model):
        self.http = HTTPConnection("127.0.0.1", port)
        self.model = model
        models = self.request("tags")["models"]
        self.version = next(
            m["digest"]
            for m in models
            if m["name"] == model and not m.get("remote_host")
        )
        self.runtime = self.request("version")["version"]

    def request(self, path, data=None):
        self.http.request(
            "GET" if data is None else "POST",
            "/api/" + path,
            json.dumps(data) if data else None,
            {"Content-Type": "application/json"},
        )
        response = self.http.getresponse()
        obj = json.load(response)
        if response.status != 200:
            raise RuntimeError(obj)
        return obj

    def call(self, prompt, seed, choices):
        payload = dict(
            model=self.model,
            think=False,
            stream=False,
            messages=[dict(role="user", content=prompt)],
            options=dict(
                seed=seed,
                temperature=0 if choices else 0.7,
                num_ctx=4096,
                num_predict=8 if choices else 160,
            ),
        )
        if choices:
            payload["format"] = {"type": "string", "enum": list(choices)}
        result = self.request("chat", payload)
        content = result["message"]["content"]
        if result.get("done_reason") != "stop" or result["prompt_eval_count"] >= 3900:
            raise RuntimeError(f"response failed budget check: {result}")
        return (
            json.loads(content) if choices else content,
            dict(
                input_tokens=result["prompt_eval_count"],
                output_tokens=result["eval_count"],
                latency_ns=result["total_duration"],
            ),
        )


def schedule(block):
    arms = list(ARMS)
    random.Random(f"order/{block}").shuffle(arms)
    i, j = arms.index("independent"), arms.index("replay")
    if i > j:
        arms[i], arms[j] = arms[j], arms[i]
    return arms


def panel(block, n):
    return [block * 10000 + i for i in range(n)]


def select(old, new, before, after):
    return new if after > before else old


def reference(task, kind):
    rng = random.Random(str(task.laws))

    def choose(menu):
        if kind == "random":
            return rng.choice(list(menu))
        return max(menu, key=lambda k: split(menu[k]))

    return play(task, choose, lambda _: None)


def seed_for(*parts):
    return int(digest(str(parts))[:7], 16)


class Experiment:
    def __init__(self, provider, log):
        self.provider = provider
        self.log = log

    def ask(self, role, prompt, choices=None):
        ctx = self.log.ctx
        seed = seed_for(
            ctx["seed"],
            ctx["episode"],
            role,
            "alternate"
            if role == "question" and ctx["condition"] == "replay"
            else "paired",
        )
        text, usage = self.provider.call(prompt, seed, choices)
        self.log.emit(
            event="inference",
            role=role,
            prompt=prompt,
            response=text,
            sampling_seed=seed,
            **usage,
        )
        return validate(role, text)

    def trial(self, stage, key, method, role):
        t = generate(stage, key)
        events = []

        def emit(event):
            events.append(event)
            self.log.emit(**event)

        old = self.log.ctx
        self.log.ctx = old | dict(
            task_id=f"{stage}/{key}",
            task_family=t.family,
            stage=stage,
            purpose=role,
            policy_version=digest(method),
        )
        result = play(t, lambda m: self.ask("choose", query_prompt(m, method), m), emit)
        self.log.emit(event="result", **result)
        self.log.ctx = old
        trace = []
        for commit, obs in ((events[0], events[1]), (events[2], events[3])):
            probe = commit["probe"]
            trace.append(
                f"tested {probe}:{commit['menu'][probe]} got {obs['outcome']}, {obs['remaining']} remain"
            )
        return result, ", ".join(trace) + f"; final accuracy {result['score']}"

    def learn(self, b, arm, donor):
        method = BASE
        evidence = Evidence([], [])
        for ep in (1, 2):
            self.log.ctx = dict(
                seed=b, condition=arm, episode=ep, policy_version=digest(method)
            )
            x, y = history(b, ep, arm)
            evidence.focal.append(self.trial("exposure", x, method, "focal")[1])
            evidence.peer.append(self.trial("exposure", y, BASE, "practice")[1])
            notes = "\n".join(evidence.focal)
            intro = (
                "You have two tests to identify a hidden law. Each test's bits show the predictions "
                "of equally likely surviving laws. After each test, incompatible laws are removed. "
                "Remaining laws vote on unseen cases. "
            )
            question = self.ask(
                "question",
                intro
                + f"Method: {method}\nRecords: {notes}\nAsk one short question about improving test selection. Under 22 words.",
            )
            if arm == "replay":
                reply = donor[ep]
                self.log.emit(event="replay", response=reply, source="independent")
            else:
                reply = self.ask(
                    "advice",
                    intro
                    + f"Records: {evidence.context(arm)}\nQuestion: {question}\nGive one practical tip under 30 words. No preamble.",
                )
                if arm == "independent":
                    donor[ep] = reply
            candidate = self.ask(
                "policy",
                intro
                + f"Current: {method}\nRecords: {notes}\nQuestion: {question}\nSuggestion: {reply}\n"
                "Write one general instruction for choosing a test, under 30 words. No specific labels, examples or commentary.",
            )

            def check(rule, label):
                return stats.mean(
                    self.trial("development", seed_for(b, ep, i), rule, label)[0][
                        "score"
                    ]
                    for i in range(3)
                )

            before = check(method, "incumbent")
            after = check(candidate, "candidate")
            retained = select(method, candidate, before, after)
            self.log.emit(
                event="revision",
                parent=digest(method),
                proposal=candidate,
                retained=digest(retained),
                before=before,
                after=after,
                accepted=retained != method,
            )
            method = retained
        self.log.freeze(b, arm, method)
        return "\n".join(evidence.focal + evidence.peer)

    def block(self, b, n):
        donor = {}
        for arm in schedule(b):
            notes = self.learn(b, arm, donor)
            if arm == "independent":
                facts = notes
        self.log.ctx = dict(seed=b)
        frozen = self.log.seal(b)
        policies = {"pre": BASE, **frozen, "facts": BASE + "\n" + facts}
        self.log.emit(event="facts", method=policies["facts"])
        measures = {k: [] for k in (*policies, "random", "balanced")}
        for key in panel(b, n):
            t = generate("test", key)
            for kind in ("random", "balanced"):
                result = reference(t, kind)
                self.log.emit(
                    event="reference",
                    condition=kind,
                    task_id=f"test/{key}",
                    task_family=t.family,
                    **result,
                )
                measures[kind].append(result)
            order = list(policies)
            random.Random(f"test/{key}").shuffle(order)
            for arm in order:
                self.log.ctx = dict(
                    seed=b, episode=0 if arm == "pre" else 3, condition=arm
                )
                measures[arm].append(
                    self.trial("test", key, policies[arm], "solo_test")[0]
                )
        summary = {
            a: {
                metric: stats.mean(r[metric] for r in records)
                for metric in ("score", "bits")
            }
            for a, records in measures.items()
        }
        self.log.ctx = dict(seed=b)
        self.log.emit(event="summary", measures=summary)
        return [
            dict(
                seed=b,
                condition=a,
                pre=summary["pre"]["score"],
                post=summary[a]["score"],
            )
            for a in ARMS
        ]


def main():
    p = argparse.ArgumentParser()
    p.add_argument("folder", type=Path)
    p.add_argument("--model", default=MODEL)
    p.add_argument("--port", type=int, default=18473)
    p.add_argument("--blocks", type=int, default=5)
    p.add_argument("--first", type=int, default=100)
    p.add_argument("--tasks", type=int, default=10)
    args = p.parse_args()
    if not 1 <= args.blocks <= 100 or not 2 <= args.tasks <= 100 or args.tasks % 2:
        p.error("use 1-100 blocks and an even 2-100 tasks")
    model = Ollama(args.port, args.model)
    config = dict(
        run_id=args.folder.name,
        model_version=model.version,
        runtime=model.runtime,
        model=args.model,
        first=args.first,
        blocks=args.blocks,
        tasks=args.tasks,
        code={
            f: digest(Path(__file__).with_name(f).read_text())
            for f in ("pilot.py", "benchmark.py")
        },
    )
    with Ledger(args.folder, config) as log:
        experiment = Experiment(model, log)
        results = []
        for b in range(args.first, args.first + args.blocks):
            results.extend(experiment.block(b, args.tasks))
            print(f"Block {b} complete", flush=True)
        report = dict(trajectories=results, analysis=analyze(results))
        (args.folder / "results.json").write_text(json.dumps(report, indent=2) + "\n")


if __name__ == "__main__":
    main()
