"""One simultaneous choice between two procedures and an unaided instrument."""

import argparse
import io
import json
from collections import Counter
from functools import lru_cache
from itertools import combinations, product
from pathlib import Path
from statistics import mean

import applicability as prior
import matching
import reuse
from execution import exchange
from human_pilot import LABELS, PROFILE
from pilot import Ollama, seed_for

GOALS = {
    "predict": (
        "全地層は等確率です。色ごとに二種類の鉱物の有無を各々多数決で推定し、二種類の平均正答率が最高になる観測法を選びます。",
        "各地層の可能性は同じです。同色の地層内で各鉱物の多い方の状態を答えます。両方の鉱物にわたって平均した的中率を最大にします。",
    ),
    "separate": (
        "全地層から異なる二層を等確率に抽出します。その二層に別々の色が出る確率を最も高くします。",
        "全地層から作れる二つの地層の組のうち、観測色が異なる組の割合を最大にします。",
    ),
    "one": (
        "全地層は等確率です。色ごとに鉱物1の有無を多数決で推定し、この鉱物だけの正答率が最高になる観測法を選びます。",
        "各地層の可能性は同じです。同色の地層内で鉱物1の多い方の状態を答えます。この一種類だけの的中率を最大にします。",
    ),
    "within": (
        "鉱物1が存在する地層から異なる二層を等確率に抽出します。その二層に別々の色が出る確率を最も高くします。",
        "鉱物1を含む地層だけから作れる二つの地層の組のうち、観測色が異なる組の割合を最大にします。",
    ),
}
TRUTH = dict(predict="learned", separate="counter", one="self", within="self")
TAGS = ["予測", "識別", "その他"]
GLOSSARY = [
    "予測＝全地層で二つの鉱物の有無をそれぞれ当てる平均正答率",
    "識別＝全地層の異なる二つを色で見分ける確率",
    "その他＝上記のどちらとも異なる目的",
]
COMMANDS = ["甲", "乙", "自力"]
MODES = ("free", "match", "fixed", "keyword", "direct", "oracle")


def restricted(probes, target):
    one = []
    within = []
    for p in probes:
        cells = Counter(zip(p, target, strict=True))
        one.append(sum(max(cells[c, "0"], cells[c, "1"]) for c in "0123") / len(p))
        subset = [c for c, v in zip(p, target, strict=True) if v == "1"]
        within.append(mean(a != b for a, b in combinations(subset, 2)))
    return one, within


@lru_cache(maxsize=20)
def panel(layout, index, rule):
    extra = ("one", "within")[index % 2]
    for attempt in range(1000):
        probes, targets = reuse.panel(layout, f"select32-{index}-{attempt}")
        if targets[0].count("1") < 2:
            continue
        third = restricted(probes, targets[0])[index % 2]
        if third.count(max(third)) != 1:
            continue
        scores, tools = matching.verify(layout, rule, probes, targets)
        if third.index(max(third)) not in tools.values():
            scores[extra] = third
            return probes, targets, scores, tools
    raise ValueError("no conflict panel")


def route(goal, learned, counter):
    if None in (goal, learned, counter):
        return None
    if goal == "その他" or learned == counter:
        return "self"
    if goal == learned:
        return "learned"
    if goal == counter:
        return "counter"
    return "self"


def keyword(text):
    if "鉱物1" in text:
        return "self"
    return "counter" if "二層" in text or "組" in text else "learned"


def rotate(ask, key, prompt, lines=GLOSSARY, labels=TAGS):
    return [
        prior.answer(
            ask,
            f"{key}/{i}",
            prompt + "\n" + "\n".join(lines[i:] + lines[:i]),
            labels,
            seed_for(key),
        )
        for i in range(3)
    ]


def trial(ask, layout, index, rule, programs, purposes):
    probes, targets, scores, tools = panel(layout, index, rule)
    table = "\n".join(f"{k} {p}" for k, p in zip(LABELS, probes, strict=True))
    options = ["learned", "counter"]
    if index // 2:
        options.reverse()
    options.append("self")
    lines = [COMMANDS[j] + " " + programs[name] for j, name in enumerate(options[:2])]
    lines.append("自力 どちらも使わず自分で観測法を選ぶ")
    for goal, utilities in scores.items():
        key = f"select32/{layout}/{index}/{goal}"
        wording = (index % 2) ^ (index // 2) ^ int(layout in ("cbad", "dabc"))
        text = GOALS[goal][wording]
        task = (
            text
            + "各列が一つの地層です。四つの観測法の色(0〜3)と鉱物の有無(1/0)を示します。\n"
            + table
            + f"\n鉱物1 {targets[0]}\n鉱物2 {targets[1]}"
        )
        letter = prior.answer(
            ask,
            key + "/direct",
            task + "\n観測法を一つ選び、記号だけで回答。",
            list(LABELS),
            seed_for(key),
        )
        direct = LABELS.index(letter) if letter else None
        goals = rotate(
            ask,
            key + "/goal",
            task + "\n今回最大化する量は何ですか。次の名称だけで回答。",
        )
        choices = rotate(
            ask,
            key + "/free",
            task
            + "\n今回の目的に合う手続きを一つ選びます。どちらも該当しなければ自力を選びます。先頭の語だけで回答。",
            lines,
            COMMANDS,
        )
        decisions = dict(
            free=[options[COMMANDS.index(c)] if c else None for c in choices],
            match=[
                route(*args)
                for args in product(goals, purposes["learned"], purposes["counter"])
            ],
            fixed=[route(g, "予測", "識別") for g in goals],
            keyword=[keyword(text)],
            direct=["self"],
            oracle=[TRUTH[goal]],
        )
        yield dict(
            layout=layout,
            index=index,
            goal=goal,
            wording=wording,
            truth=TRUTH[goal],
            utilities=utilities,
            direct=direct,
            tools=tools,
            goals=goals,
            options=options,
            **{m: decisions[m] for m in MODES[:4]},
            scores={
                m: mean(
                    reuse.outcome(utilities, direct, True, tools.get(a))
                    for a in actions
                )
                for m, actions in decisions.items()
            },
        )


def summarize(rows):
    summary = {}
    for mode in MODES:
        stats = {}
        for goal in GOALS:
            part = [r for r in rows if r["goal"] == goal]
            stats[goal] = dict(
                utility=mean(r["scores"][mode] for r in part),
                delta=mean(r["scores"][mode] - r["scores"]["direct"] for r in part),
            )
            if mode in MODES[:4]:
                stats[goal]["accuracy"] = mean(
                    r[mode].count(r["truth"]) / len(r[mode]) for r in part
                )
        if mode in MODES[:4]:
            known = [stats[g] for g in ("predict", "separate")]
            unknown = [stats[g] for g in ("one", "within")]
            stats["accuracy"] = mean(
                [x["accuracy"] for x in known] + [mean(x["accuracy"] for x in unknown)]
            )
            stats["passed"] = (
                all(matching.reaches(x["accuracy"], 0.8) for x in known + unknown)
                and all(matching.reaches(x["delta"], 0.02) for x in known)
                and all(matching.reaches(x["delta"], -0.01) for x in unknown)
            )
        summary[mode] = stats
    summary["advantage"] = matching.reaches(
        summary["match"]["accuracy"] - summary["free"]["accuracy"], 0.1
    )
    return summary


def run(request):
    def ask(key, body):
        body["options"]["num_ctx"] = 2048
        return request(key, body)

    rows = []
    purposes = {}
    for layout, rule in prior.library().items():
        programs = {
            k: prior.program(layout, rule, k == "counter") for k in matching.OBJECTIVES
        }
        purposes[layout] = {
            k: rotate(
                ask,
                f"select32/{layout}/{k}/purpose",
                code + "\n最大化する量は何ですか。次の名称だけで回答。",
            )
            for k, code in programs.items()
        }
        for i in range(4):
            rows.extend(trial(ask, layout, i, rule, programs, purposes[layout]))
    return dict(
        archive=prior.ARCHIVE, purposes=purposes, rows=rows, summary=summarize(rows)
    )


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
