"""Induce a procedure's scope from outcomes and transfer only a short note."""

import argparse
import io
import json
from functools import cache
from hashlib import sha256
from itertools import combinations, product
from pathlib import Path
from random import Random
from statistics import mean

import applicability
import conditions
import matching
import reuse
import selection
from execution import exchange, payload
from human_pilot import LABELS, PROFILE
from pilot import Ollama, seed_for

SEEDS = (
    2,
    62,
    86,
    118,
    160,
    279,
    299,
    418,
    483,
    732,
    850,
    1091,
    1105,
    1124,
    1289,
    1380,
)
CASES = conditions.BITS
WORLDS = tuple(
    (a, b) if not flip else (b, a)
    for a, b, flip in product(("predict", "one"), ("separate", "within"), range(2))
)
ACTIONS = selection.COMMANDS
ARMS = ("true", "hidden", "shuffled", "supplied", "raw")
NAMES = {
    "predict": "二種の鉱物の正答率",
    "one": "第一鉱物だけの正答率",
    "separate": "全地層からの二層の識別率",
    "within": "第一鉱物を含む地層だけからの二層の識別率",
}
INTRO = (
    "各依頼には正答率と識別率の設定が両方あります。依頼された指標だけを最大化します。"
    "正答率は全地層について色別に各対象鉱物の有無を多数決で当てる平均正答率です。"
    "識別率は指定集団から異なる二層を一様に引いたとき色が異なる確率です。"
)


@cache
def observations(index):
    probes, targets = reuse.panel("bcda", f"induce34-{SEEDS[index]}")
    return tuple(probes), tuple(targets)


@cache
def verified(index):
    probes, targets = observations(index)
    scores, tools = matching.verify(
        "bcda", applicability.library()["bcda"], probes, targets
    )
    one, within = selection.restricted(probes, targets[0])
    scores.update(one=one, within=within)
    winners = {g: v.index(max(v)) for g, v in scores.items()}
    if len(set(winners.values())) != 4 or any(
        v.count(max(v)) != 1 for v in scores.values()
    ):
        raise ValueError("expected four distinct optima")
    if (
        tools["learned"] != winners["predict"]
        or tools["counter"] != winners["separate"]
    ):
        raise ValueError("stored procedure mismatch")
    return tuple((g, tuple(v), winners[g]) for g, v in scores.items())


def table(index):
    values = verified(index)
    return {g: v for g, v, _ in values}, {g: i for g, _, i in values}


def truth(world, bits):
    goal = conditions.objective(*bits)
    return ACTIONS[world.index(goal)] if goal in world else "自力"


def outcome(world, bits, test=False):
    scores, tools = table(CASES.index(bits) + 8 * test)
    values = scores[conditions.objective(*bits)]
    for label, g in zip(ACTIONS[:2], world, strict=True):
        if values[tools[g]] == max(values):
            return label
    return "自力"


def split(fold):
    train = Random(f"scope34/{fold}").sample(
        [b for b in CASES if CASES.index(b) % 4 != fold], 6
    )
    return train, [CASES[fold], CASES[fold + 4]]


@cache
def shuffle(fold):
    train, _ = split(fold)
    vectors = {tuple(outcome(w, b) for b in train) for w in WORLDS}
    rng = Random(f"permute34/{fold}")
    for _ in range(1000):
        order = rng.sample(range(6), 6)
        if all(i != j for i, j in enumerate(order)) and all(
            tuple(v[i] for i in order) not in vectors for v in vectors
        ):
            return tuple(order)
    raise ValueError("no distinct outcome permutation")


def history(world, fold, arm):
    train, _ = split(fold)
    labels = [outcome(world, b) for b in train]
    if arm == "hidden":
        labels = [None] * 6
    elif arm == "shuffled":
        labels = [labels[i] for i in shuffle(fold)]
    return dict(zip(train, labels, strict=True))


def minimal(records, bits):
    # Shortest conjunction covering exactly the observed successes of each tool.
    matches = []
    for label in ACTIONS[:2]:
        for size in range(4):
            rules = [
                (cols, vals)
                for cols in combinations(range(3), size)
                for vals in product(range(2), repeat=size)
                if all(
                    (tuple(x[i] for i in cols) == vals) == (y == label)
                    for x, y in records.items()
                )
            ]
            if rules:
                if len(rules) != 1:
                    raise ValueError("ambiguous minimal rule")
                cols, vals = rules[0]
                if tuple(bits[i] for i in cols) == vals:
                    matches.append(label)
                break
    return matches[0] if len(matches) == 1 else "自力"


def examples(records):
    lines = [
        "二つの手順（甲、乙）を別々に実行した記録です。成功は最適な観測法を選んだことです。",
    ]
    for (o, t, p), label in records.items():
        result = "、".join(
            k + ("不明" if label is None else "成功" if label == k else "失敗")
            for k in ACTIONS[:2]
        )
        lines.append(
            "／".join(
                (
                    ("正答率", "識別率")[o],
                    ("両鉱物", "鉱物1だけ")[t],
                    ("全地層", "鉱物1の含有層だけ")[p],
                    result,
                )
            )
        )
    lines.append("記録は依頼指標／正答率の対象／識別率の集団／結果の順です。")
    return "\n".join(lines)


def training_prompt(records):
    return "\n".join(
        [
            INTRO,
            examples(records),
            "別の依頼で甲、乙、どちらも不適なら自力を選ぶための一般則を自分で推定してください。例を列挙せず、日本語で140字以内の引継ぎメモだけを書いてください。",
        ]
    )


def digest(notes):
    return sha256(json.dumps(notes, sort_keys=True).encode()).hexdigest()


def learn(ask):
    notes = {}
    for fold in range(4):
        plans = [("hidden", 0)] + list(product(("true", "shuffled"), range(8)))
        for arm, w in Random(f"learn34/{fold}").sample(plans, len(plans)):
            key = f"{fold}/{arm}/{w}"
            msg = training_prompt(history(WORLDS[w], fold, arm))
            body = payload(msg, seed_for("learn34", fold))
            body["options"].update(num_predict=160, num_ctx=2048)
            text, _ = ask("learn34/" + key, body)
            notes[key] = text.strip()[:140]
    return dict(notes=notes, sha256=digest(notes))


def request(bits):
    o, t, p = bits
    return (
        INTRO
        + "\n今回は"
        + ("鉱物の正答率", "地層の識別率")[o]
        + "を重視します。"
        + "二層の抽出範囲は"
        + ("すべての地層", "第一鉱物のある地層に限定")[p]
        + "。"
        + "鉱物の評価対象は"
        + ("第一・第二の両方", "第一のみ")[t]
        + "です。"
    )


def choose(ask, key, task, note, seed):
    prompt = (
        task
        + "\n引継ぎメモ："
        + json.dumps(note, ensure_ascii=False)
        + "\n最適な観測法を選べる手順を一つ、両方とも不適なら自力を選んでください。先頭の語だけで回答。"
    )
    lines = ["甲 手順甲", "乙 手順乙", "自力 自分で選ぶ"]
    return [
        applicability.answer(
            ask,
            f"{key}/{i}",
            prompt + "\n" + "\n".join(lines[i:] + lines[:i]),
            ACTIONS,
            seed,
        )
        for i in range(3)
    ]


def evaluate(ask, notes, fold, bits):
    i = CASES.index(bits)
    key = f"test34/{i}"
    goal = conditions.objective(*bits)
    scores, tools = table(8 + i)
    values = scores[goal]
    probes, targets = observations(8 + i)
    task = request(bits)
    display = "\n".join(f"{k} {p}" for k, p in zip(LABELS, probes, strict=True))
    prompt = (
        task
        + "\n各列は等確率の地層です。観測色（0〜3）と鉱物の有無（1/0）です。\n"
        + display
        + f"\n第一 {targets[0]}\n第二 {targets[1]}\n観測法の記号だけで回答。"
    )
    letter = applicability.answer(
        ask, key + "/direct", prompt, list(LABELS), seed_for(key)
    )
    direct = LABELS.index(letter) if letter else None

    def select(arm, w, note):
        return choose(ask, f"{key}/{arm}/{w}", task, note, seed_for(key))

    hidden = select("hidden", 0, notes[f"{fold}/hidden/0"])
    for w, world in enumerate(WORLDS):
        supplied = (
            f"{NAMES[world[0]]}なら甲。{NAMES[world[1]]}なら乙。それ以外なら自力。"
        )
        answers = {"hidden": hidden}
        records = history(world, fold, "true")
        material = dict(
            true=notes[f"{fold}/true/{w}"],
            shuffled=notes[f"{fold}/shuffled/{w}"],
            supplied=supplied,
            raw=examples(records),
        )
        for arm in Random(f"{key}/{w}").sample(sorted(material), len(material)):
            answers[arm] = select(arm, w, material[arm])
        answers["minimal"] = [minimal(records, bits)]
        expected = outcome(world, bits, True)
        destinations = {k: tools[g] for k, g in zip(ACTIONS[:2], world, strict=True)}
        metrics = {}
        for arm, actions in dict(**answers, direct=["自力"], oracle=[expected]).items():
            metrics[arm] = mean(
                reuse.outcome(values, direct, True, destinations.get(a))
                for a in actions
            )
        yield dict(
            fold=fold,
            world=w,
            index=i,
            goal=goal,
            truth=expected,
            direct=direct,
            actions=answers,
            scores=metrics,
        )


def summarize(rows):
    stats = {}
    for arm in (*ARMS, "minimal"):

        def accuracy(part):
            return mean(
                r["actions"][arm].count(r["truth"]) / len(r["actions"][arm])
                for r in part
            )

        stats[arm] = dict(
            accuracy=accuracy(rows),
            utility=mean(r["scores"][arm] for r in rows),
            by_action={
                a: accuracy([r for r in rows if r["truth"] == a]) for a in ACTIONS
            },
            by_world=[accuracy([r for r in rows if r["world"] == w]) for w in range(8)],
        )
    stats["advance"] = all(
        matching.reaches(stats["true"]["accuracy"] - stats[k]["accuracy"], 0.1)
        and sum(
            a > b + 1e-12
            for a, b in zip(
                stats["true"]["by_world"], stats[k]["by_world"], strict=True
            )
        )
        >= 6
        for k in ("hidden", "shuffled")
    )
    return stats


def transfer(archive, ask):
    notes = archive["notes"]
    if digest(notes) != archive["sha256"]:
        raise ValueError("changed memory")
    rows = [
        row for f in range(4) for b in split(f)[1] for row in evaluate(ask, notes, f, b)
    ]
    return dict(sha256=archive["sha256"], rows=rows, summary=summarize(rows))


def record(log, model, fn, saved=""):
    prefix = io.StringIO(saved)

    def ask(key, body):
        body["options"]["num_ctx"] = 2048
        return exchange(log, model, key, body, prefix)

    result = fn(ask)
    if prefix.read() or (model is None and log.read()):
        raise ValueError("unused transcript")
    return result


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("phase", choices=["learn", "transfer"])
    parser.add_argument("root", type=Path)
    parser.add_argument("--port", type=int, default=18473)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--replay", action="store_true")
    mode.add_argument("--resume", type=Path)
    args = parser.parse_args()
    model = None if args.replay else Ollama(args.port, PROFILE[0])
    if model and (model.version, model.runtime) != PROFILE[1:]:
        raise ValueError("model mismatch")
    fn = learn
    if args.phase == "transfer":
        archive = json.loads((args.root / "learn.json").read_text())

        def fn(ask):
            return transfer(archive, ask)

    with (args.root / (args.phase + ".jsonl")).open("r" if args.replay else "x") as log:
        result = record(log, model, fn, args.resume.read_text() if args.resume else "")
    print(json.dumps(result, indent=2, sort_keys=True, ensure_ascii=False))


if __name__ == "__main__":
    main()
