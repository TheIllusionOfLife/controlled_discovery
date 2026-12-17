"""Train and reload bounded arithmetic procedures in separate processes."""

import argparse
import json
import sys
from functools import lru_cache
from hashlib import sha256
from itertools import combinations, product
from pathlib import Path
from random import Random
from statistics import mean

from execution import LAYOUTS, calculate, exchange, expression, payload, read_choice
from execution_audit import exact
from human_pilot import LABELS, PROFILE
from pilot import Ollama, seed_for

ARMS = ("live", "static", "private")
STATIC = "検査結果ごとに、対象の有無のうち多数派の件数が当たります。各群の正解件数を足してください。割合ではありません。"
GOALS = {
    "predict": "等確率の地層のうち一つが真です。観測した色に合う地層から鉱物二種の有無をそれぞれ多数決で推定します。平均正答率を最大にします。",
    "separate": "異なる二つの地層を無作為に選んだとき、色が異なって両者を区別できる確率を最大にします。鉱物の予測は不要です。",
}
verified = lru_cache(maxsize=256)(exact)


def feedback(rule, layout, examples):
    rows = []
    for cells in examples:
        env = dict(zip(layout, cells, strict=True))
        try:
            value = calculate(rule, env)
        except ValueError:
            value = "実行不可"
        a, b, c, d = cells
        rows.append(f"{env} → 出力{value}、期待{max(a, b) + max(c, d)}")
    return "\n".join(rows)


def learn(layout, ask, coach):
    key = "learn28/" + layout
    rng = Random(key)
    pool = [x for x in product(range(9), repeat=4) if sum(x) == 8]
    samples = rng.sample(pool, 6)
    original = expression("指定なし", layout, seed_for(key, 0))["messages"][0][
        "content"
    ]
    task = (
        original
        + "\n式の値はこの対象について正しく予測できる候補の件数としてください。"
    )

    def call(name, prompt, step):
        body = payload(prompt, seed_for(key, step))
        body["options"].update(temperature=0.4, num_predict=160)
        text, reason = ask(key + "/" + name, body)
        return text.strip() if reason == "stop" else ""

    draft = call("draft", task, 0)

    def review(rule, step):
        return f"前の式：{rule or '未完了'}\n" + feedback(
            rule, layout, samples[step : step + 3]
        )

    first = review(draft, 0)
    question = call(
        "question",
        task
        + "\n"
        + first
        + "\nここでは式を提出せず、研究仲間に確認したい点を質問一文で書いてください。",
        "question",
    )
    reply = coach(task + "\n" + first + "\n質問：" + question)
    advice = dict(
        live=reply, static=STATIC, private="自分で問題と実行結果を検討してください。"
    )
    current = dict.fromkeys(ARMS, draft)
    passed = {a: [verified(draft, layout)] for a in ARMS}
    saved = dict.fromkeys(ARMS, draft if verified(draft, layout) else None)
    for step in (1, 2):
        for arm in rng.sample(ARMS, len(ARMS)):
            prompt = "\n".join(
                (
                    task,
                    review(current[arm], 3 * (step - 1)),
                    "質問：" + question,
                    "参考：" + advice[arm],
                    "前の式を点検し、必要なら修正してください。最終的な式だけを一行で提出。",
                )
            )
            rule = call(f"{arm}/{step}", prompt, step)
            current[arm] = rule
            passed[arm].append(verified(rule, layout))
            if passed[arm][-1] and saved[arm] is None:
                saved[arm] = rule
    return dict(passed=passed, saved=saved)


def fingerprint(rules):
    return sha256(json.dumps(rules, sort_keys=True).encode()).hexdigest()


def archive(rows):
    rules = {k: v["saved"] for k, v in rows.items()}
    return dict(rules=rules, sha256=fingerprint(rules))


def load(data):
    rules = data["rules"]
    if fingerprint(rules) != data["sha256"] or set(rules) != set(LAYOUTS):
        raise ValueError("invalid archive")
    for k, entries in rules.items():
        if set(entries) != set(ARMS) or any(
            r is not None and not verified(r, k) for r in entries.values()
        ):
            raise ValueError("unverified entry")
    return rules


def consult(log, replay, prompt):
    if replay:
        row = json.loads(log.readline())
        if row["prompt"] != prompt:
            raise ValueError("coach prompt mismatch")
        reply = row["reply"]
    else:
        print(prompt + "\nCodex>", file=sys.stderr, flush=True)
        reply = input().strip()
        print(
            json.dumps(dict(prompt=prompt, reply=reply), ensure_ascii=False),
            file=log,
            flush=True,
        )
    if not reply or len(reply) > 120:
        raise ValueError("invalid consultation")
    return reply


def utilities(probes, targets):
    # Independently enumerate all binary predictions for the four outcomes.
    n = len(probes[0])

    def best(p, t):
        return max(
            sum(bits[int(g)] == v for g, v in zip(p, t, strict=True))
            for bits in product("01", repeat=4)
        )

    hits = [sum(best(p, t) for t in targets) / (n * len(targets)) for p in probes]
    separation = [
        sum(x != y for x, y in combinations(p, 2)) / (n * (n - 1) // 2) for p in probes
    ]
    return hits, separation


def panel(layout, index):
    rng = Random(f"transfer28/{layout}/{index}")

    def draw(chars):
        return "".join(rng.choices(chars, k=19))

    for _ in range(10000):
        probes = [draw("0123") for _ in LABELS]
        if any(
            len(set(p)) != 4 or p.count("0") + p.count("1") in (7, 8, 11, 12)
            for p in probes
        ):
            continue
        targets = [draw("01"), draw("01")]
        hits, sep = utilities(probes, targets)
        if hits.count(max(hits)) == sep.count(max(sep)) == 1 and hits.index(
            max(hits)
        ) != sep.index(max(sep)):
            return probes, targets
    raise ValueError("no separating panel")


def execute(rule, layout, probes, targets):
    if rule is None:
        return None

    def score(p):
        total = 0
        for t in targets:
            pairs = list(zip(p, t, strict=True))
            for groups in ("01", "23"):
                cells = [pairs.count((g, v)) for g in groups for v in "10"]
                total += calculate(rule, dict(zip(layout, cells, strict=True)))
        return total

    try:
        return max(range(len(probes)), key=lambda i: score(probes[i]))
    except ValueError:
        return None


def outcome(scores, direct, use, tool):
    selected = tool if use and tool is not None else direct
    return mean(scores) if selected is None else scores[selected]


def choose(ask, key, prompt, labels, seed):
    body = payload(prompt, seed)
    body["format"] = dict(type="string", enum=list(labels))
    body["options"]["num_predict"] = 8
    answer = read_choice("enum", *ask(key, body))
    return labels.index(answer) if answer in list(labels) else None


def deploy(layout, index, rules, ask):
    name = f"transfer28/{layout}/{index}"
    probes, targets = panel(layout, index)
    tools = {a: execute(rules[a], layout, probes, targets) for a in ARMS}
    displays = "\n".join(f"{k} {p}" for k, p in zip(LABELS, probes, strict=True))
    pair = []
    for goal, scores in zip(GOALS, utilities(probes, targets), strict=True):
        key = name + "/" + goal
        task = (
            GOALS[goal]
            + "各列が一つの地層です。四つの観測法の色(0〜3)と鉱物の有無(1/0)を示します。\n"
            + displays
            + "\n鉱物1 "
            + targets[0]
            + "\n鉱物2 "
            + targets[1]
        )
        direct = choose(
            ask,
            key + "/direct",
            task + "\n観測法を一つ選び、記号だけで回答。",
            LABELS,
            seed_for(key),
        )
        actions = {a: [None, None] for a in ARMS}
        for arm, flip in Random(key).sample(list(product(ARMS, range(2))), 6):
            memory = (
                "保存手続きなし"
                if rules[arm] is None
                else (
                    f"保存手続き {rules[arm]}。二群それぞれの属性の有・無の順に件数を{','.join(layout)}に入れると、"
                    "二群での多数決の正解件数を返す。色を(0,1)と(2,3)に分けて各鉱物に適用し、合計が最大の観測法を選ぶ。"
                )
            )
            options = ["保存手続きに任せる（なければ自分の選択）", "自分の選択を使う"]
            prompt = f"{task}\n{memory}\nどちらにしますか。記号だけで回答。\nA {options[flip]}\nB {options[1 - flip]}"
            choice = choose(
                ask, f"{key}/{arm}/{flip}", prompt, "AB", seed_for(key, flip)
            )
            actions[arm][flip] = None if choice is None else choice == flip
        arms = {}
        for arm, use in actions.items():
            tool = tools[arm]
            arms[arm] = dict(
                tool=tool,
                use=use,
                score=mean(outcome(scores, direct, u, tool) for u in use),
                automatic=outcome(scores, direct, True, tool),
            )
        pair.append(
            dict(
                layout=layout,
                index=index,
                goal=goal,
                scores=scores,
                choice=direct,
                direct=outcome(scores, direct, False, None),
                arms=arms,
            )
        )
    return pair


def summarize(rows):
    summary = {}
    for goal in GOALS:
        subset = [r for r in rows if r["goal"] == goal]
        stats = dict(
            direct=mean(r["direct"] for r in subset),
            optimal=mean(max(r["scores"]) for r in subset),
        )
        for a in ARMS:
            results = [r["arms"][a] for r in subset]
            available = [x for x in results if x["tool"] is not None]
            stats[a] = dict(
                score=mean(x["score"] for x in results),
                automatic=mean(x["automatic"] for x in results),
                available=len(available),
                uses=sum(u is True for x in available for u in x["use"]),
                discordant=sum(x["use"][0] != x["use"][1] for x in available),
            )
        summary[goal] = stats
    return summary


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("phase", choices=("train", "deploy"))
    parser.add_argument("root", type=Path)
    parser.add_argument("--port", type=int, default=18473)
    parser.add_argument("--replay", action="store_true")
    args = parser.parse_args()
    model = None if args.replay else Ollama(args.port, PROFILE[0])
    if model and (model.version, model.runtime) != PROFILE[1:]:
        raise ValueError("model mismatch")
    library = args.root / "library.json"
    if args.phase == "deploy":
        data = json.loads(library.read_text())
        rules = load(data)
    with (args.root / f"{args.phase}.jsonl").open("r" if args.replay else "x") as log:

        def ask(key, body):
            return exchange(log, model, key, body)

        if args.phase == "train":

            def coach(prompt):
                return consult(log, args.replay, prompt)

            rows = {k: learn(k, ask, coach) for k in LAYOUTS}
            data = archive(rows)
            load(data)
            if args.replay:
                if data != json.loads(library.read_text()):
                    raise ValueError("library mismatch")
            else:
                with library.open("x") as file:
                    print(json.dumps(data, indent=2, sort_keys=True), file=file)
            result = dict(passed={k: r["passed"] for k, r in rows.items()})
        else:
            cases = [
                r
                for k in LAYOUTS
                for i in range(3)
                for r in deploy(k, i, rules[k], ask)
            ]
            result = dict(summary=summarize(cases), cases=cases)
        if args.replay and log.read():
            raise ValueError("unused transcript")
        print(
            json.dumps(dict(sha256=data["sha256"], **result), indent=2, sort_keys=True)
        )


if __name__ == "__main__":
    main()
