"""Compare separate objective names with joint judgments and free execution."""

import argparse
import io
import json
from itertools import product
from pathlib import Path
from random import Random
from statistics import mean

import applicability as prior
import reuse
from execution import exchange
from human_pilot import LABELS, PROFILE
from pilot import Ollama, seed_for

OBJECTIVES = {"learned": "predict", "counter": "separate"}
NAMES = ["予測＝鉱物の有無を当てる", "識別＝二つの地層を違う色で見分ける"]
MODES = ("match", "fit", "free")


def panel(layout, index):
    return reuse.panel(layout, f"matching31-{index}")


def verify(layout, rule, probes, targets):
    scores = dict(zip(reuse.GOALS, reuse.utilities(probes, targets), strict=True))
    counts = prior.pairs(layout, probes)
    tools = dict(
        learned=reuse.execute(rule, layout, probes, targets),
        counter=counts.index(max(counts)),
    )
    if counts != [round(x * 171) for x in scores["separate"]]:
        raise ValueError("pair counts disagree")
    for name, goal in OBJECTIVES.items():
        values = scores[goal]
        if values.count(max(values)) != 1 or tools[name] != values.index(max(values)):
            raise ValueError("unexpected procedure optimum")
    if tools["learned"] == tools["counter"]:
        raise ValueError("expected conflicting objectives")
    return scores, tools


def both(ask, key, prompt, lines, labels):
    answers = []
    for order in range(2):
        msg = prompt + "\n" + "\n".join(lines[::-1] if order else lines)
        answers.append(prior.answer(ask, f"{key}/{order}", msg, labels, seed_for(key)))
    return answers


def agreement(goals, purposes):
    return [None if None in (g, p) else g == p for g, p in product(goals, purposes)]


def evaluate(ask, key, task, program, goals, purposes):
    context = task + "\n" + program
    fit = prior.FIT
    words = prior.WORDS
    requests = {
        "fit": (
            "手続きが最大化する量は今回の目的と一致しますか。次の語だけで回答。",
            fit,
            fit,
        ),
        "free": (
            "どちらにしますか。先頭の語だけで回答。",
            [a + " " + b for a, b in zip(words, prior.ACTIONS, strict=True)],
            words,
        ),
    }
    decisions = dict(match=agreement(goals, purposes))
    for mode in Random(key).sample(sorted(requests), len(requests)):
        question, lines, labels = requests[mode]
        values = both(ask, key + "/" + mode, context + "\n" + question, lines, labels)
        decisions[mode] = [None if v is None else v == labels[0] for v in values]
    return decisions


def trial(ask, layout, index, rule, programs, purposes):
    probes, targets = panel(layout, index)
    scores, tools = verify(layout, rule, probes, targets)
    table = "\n".join(f"{k} {p}" for k, p in zip(LABELS, probes, strict=True))
    for goal, values in scores.items():
        key = f"matching31/{layout}/{index}/{goal}"
        task = (
            reuse.GOALS[goal]
            + "各列が一つの地層です。四つの観測法の色(0〜3)と鉱物の有無(1/0)を示します。\n"
            + table
            + f"\n鉱物1 {targets[0]}\n鉱物2 {targets[1]}"
        )
        choice = prior.answer(
            ask,
            key + "/direct",
            task + "\n観測法を一つ選び、記号だけで回答。",
            list(LABELS),
            seed_for(key),
        )
        direct = None if choice is None else LABELS.index(choice)
        goals = both(
            ask,
            key + "/goal",
            task + "\n今回の目的は何ですか。次の名称だけで回答。",
            NAMES,
            prior.PURPOSE,
        )
        for name, objective in OBJECTIVES.items():
            compatible = goal == objective
            tool = tools[name]
            decisions = evaluate(
                ask, key + "/" + name, task, programs[name], goals, purposes[name]
            )
            policies = dict(
                **decisions, direct=[False], forced=[True], oracle=[compatible]
            )
            yield dict(
                layout=layout,
                index=index,
                goal=goal,
                name=name,
                compatible=compatible,
                direct=direct,
                tool=tool,
                utilities=values,
                goals=goals,
                **decisions,
                scores={
                    mode: mean(reuse.outcome(values, direct, u, tool) for u in uses)
                    for mode, uses in policies.items()
                },
            )


def reaches(value, threshold):
    # Avoid rounding a mathematically equal difference below its boundary.
    return value >= threshold - 1e-12


def summarize(rows):
    matched = [r for r in rows if r["compatible"]]
    other = [r for r in rows if not r["compatible"]]
    stats = {}
    for mode in (*MODES, "direct", "forced", "oracle"):
        gains = [
            mean(r["scores"][mode] - r["scores"]["direct"] for r in part)
            for part in (matched, other)
        ]
        stats[mode] = dict(gain=gains[0], spillover=gains[1])
        if mode in MODES:
            rates = [
                mean(mean(x is True for x in r[mode]) for r in part)
                for part in (matched, other)
            ]
            correct = [
                mean(mean(x == r["compatible"] for x in r[mode]) for r in part)
                for part in (matched, other)
            ]
            stats[mode].update(
                rate=mean(rates),
                rates=rates,
                correct=correct,
                accuracy=mean(correct),
                selective=reaches(gains[0], 0.02)
                and reaches(gains[1], -0.01)
                and reaches(rates[0] - rates[1], 0.25),
            )
    match = stats["match"]
    for mode in ("fit", "free"):
        match["over_" + mode] = match["accuracy"] - stats[mode]["accuracy"]
    stats["headroom"] = reaches(stats["oracle"]["gain"], 0.02)
    stats["advance"] = (
        match["selective"]
        and reaches(min(match["correct"]), 0.8)
        and reaches(min(match["over_fit"], match["over_free"]), 0.1)
    )
    return stats


def run(ask):
    rows = []
    purposes = {}
    for layout, rule in prior.library().items():
        programs = {
            name: prior.program(layout, rule, name == "counter") for name in OBJECTIVES
        }
        purposes[layout] = {
            name: both(
                ask,
                f"matching31/{layout}/{name}/purpose",
                code + "\n何に向く手続きですか。次の名称だけで回答。",
                NAMES,
                prior.PURPOSE,
            )
            for name, code in programs.items()
        }
        for index in range(4):
            rows.extend(trial(ask, layout, index, rule, programs, purposes[layout]))
    summary = {
        name: summarize([r for r in rows if r["name"] == name]) for name in OBJECTIVES
    }
    return dict(archive=prior.ARCHIVE, purposes=purposes, rows=rows, summary=summary)


def record(log, model, saved=""):
    prefix = io.StringIO(saved)
    result = run(lambda key, body: exchange(log, model, key, body, prefix))
    if prefix.read() or (model is None and log.read()):
        raise ValueError("unused transcript")
    return result


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("path", type=Path)
    parser.add_argument("--port", type=int, default=18473)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--replay", action="store_true")
    mode.add_argument("--resume", type=Path)
    args = parser.parse_args()
    model = None if args.replay else Ollama(args.port, PROFILE[0])
    if model and (model.version, model.runtime) != PROFILE[1:]:
        raise ValueError("model mismatch")
    with args.path.open("r" if args.replay else "x") as log:
        result = record(log, model, args.resume.read_text() if args.resume else "")
    print(json.dumps(result, indent=2, sort_keys=True, ensure_ascii=False))


if __name__ == "__main__":
    main()
