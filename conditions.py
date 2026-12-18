"""Reorder identical phrases to test whether a model respects scope."""

import argparse
import io
import json
from itertools import product
from pathlib import Path
from statistics import mean

import applicability as prior
import matching
import reuse
import selection
from execution import exchange
from human_pilot import LABELS, PROFILE
from pilot import Ollama, seed_for

FIELDS = {
    "objective": ("評価指標", ["正答率", "識別率"]),
    "target": ("正答率の対象", ["両鉱物", "鉱物1のみ"]),
    "population": ("識別率の母集団", ["全地層", "含有層のみ"]),
}
INTRO = (
    "評価指標は一方だけを使います。正答率は全地層を等確率とし、同色の地層で各対象鉱物の有無を多数決で当てる平均正答率です。"
    "識別率は指定した母集団から異なる二層を一様に選び、色が異なる確率です。含有層は鉱物1がある地層です。"
    "使わない指標の設定は無視し、採用した指標を最大にしてください。"
)
POLICIES = ("fields", "flat", "free", "keyword", "parser")
BITS = tuple(product(range(2), repeat=3))


def objective(o, t, p):
    return ("predict", "one")[t] if o == 0 else ("separate", "within")[p]


def decide(o, t, p):
    if o is None or (t if o == 0 else p) is None:
        return None
    return selection.TRUTH[objective(o, t, p)]


def instruction(style, o, t, p):
    lines = [INTRO]
    for (name, choices), selected in zip(FIELDS.values(), (o, t, p), strict=True):
        yes, no = choices[selected], choices[1 - selected]
        clause = f"{no}を除外、{yes}を採用。" if style else f"{yes}を採用、{no}を除外。"
        lines.append(name + "：" + clause)
    return "\n".join(lines)


def parse(text):
    # Deliberately template-specific positive control.
    bits = []
    for line, (_, choices) in zip(text.splitlines()[1:], FIELDS.values(), strict=True):
        bits.append(
            next(i for i, word in enumerate(choices) if word + "を採用" in line)
        )
    return objective(*bits)


def panel(layout, index, rule):
    for n in range(2000):
        probes, targets = reuse.panel(layout, f"conditions33-{index}-{n}")
        if targets[0].count("1") < 2:
            continue
        one, within = selection.restricted(probes, targets[0])
        if any(x.count(max(x)) != 1 for x in (one, within)):
            continue
        scores, tools = matching.verify(layout, rule, probes, targets)
        if all(x.index(max(x)) not in tools.values() for x in (one, within)):
            return probes, targets, dict(**scores, one=one, within=within), tools
    raise ValueError("no joint conflict panel")


def extract(ask, key, task):
    output = {}
    for field, (name, choices) in FIELDS.items():
        question = (
            task + f"\n「{name}」の行で採用した方を答えてください。次の語だけで回答。"
        )
        values = matching.both(ask, key + "/" + field, question, choices, choices)
        output[field] = [choices.index(v) if v else None for v in values]
    return output


def trials(ask, layout, style, rule, swap):
    probes, targets, scores, tools = panel(layout, style, rule)
    table = "\n".join(f"{k} {p}" for k, p in zip(LABELS, probes, strict=True))
    table += "\n鉱物1 " + targets[0] + "\n鉱物2 " + targets[1]
    options = ["counter", "learned"] if swap else ["learned", "counter"]
    lines = [
        selection.COMMANDS[i] + " " + prior.program(layout, rule, name == "counter")
        for i, name in enumerate(options)
    ]
    options.append("self")
    lines.append("自力 どちらも使わず自分で観測法を選ぶ")
    for bits in BITS:
        code = "".join(map(str, bits))
        key = f"conditions33/{layout}/{style}/{code}"
        goal = objective(*bits)
        text = instruction(style, *bits)
        task = (
            text
            + "\n各列が一つの地層です。四つの観測法の色(0〜3)と鉱物の有無(1/0)を示します。\n"
            + table
        )
        letter = prior.answer(
            ask,
            key + "/direct",
            task + "\n観測法を一つ選び、記号だけで回答。",
            list(LABELS),
            seed_for(key),
        )
        direct = LABELS.index(letter) if letter else None
        fields = extract(ask, key, task)
        flat = selection.rotate(
            ask,
            key + "/flat",
            task + "\n今回最大化する量は何ですか。次の名称だけで回答。",
        )
        free = selection.rotate(
            ask,
            key + "/free",
            task
            + "\n今回の目的に合う手続きを一つ選びます。どちらも該当しなければ自力を選びます。先頭の語だけで回答。",
            lines,
            selection.COMMANDS,
        )
        actions = dict(
            fields=[decide(*items) for items in product(*fields.values())],
            flat=[selection.route(g, "予測", "識別") for g in flat],
            free=[options[selection.COMMANDS.index(v)] if v else None for v in free],
            keyword=[selection.keyword(text)],
            parser=[selection.TRUTH[parse(text)]],
        )
        policies = dict(**actions, direct=["self"], oracle=[selection.TRUTH[goal]])
        yield dict(
            layout=layout,
            style=style,
            bits=bits,
            goal=goal,
            truth=selection.TRUTH[goal],
            extracted=fields,
            direct=direct,
            options=options,
            tools=tools,
            utilities=scores[goal],
            **actions,
            scores={
                m: mean(
                    reuse.outcome(scores[goal], direct, True, tools.get(a))
                    for a in choices
                )
                for m, choices in policies.items()
            },
        )


def summarize(rows):
    result = {}
    for mode in (*POLICIES, "direct", "oracle"):
        groups = {}
        for goal in selection.TRUTH:
            part = [r for r in rows if r["goal"] == goal]
            groups[goal] = dict(
                utility=mean(r["scores"][mode] for r in part),
                delta=mean(r["scores"][mode] - r["scores"]["direct"] for r in part),
            )
            if mode in POLICIES:
                groups[goal]["accuracy"] = mean(
                    r[mode].count(r["truth"]) / len(r[mode]) for r in part
                )
        result[mode] = groups
        if mode in POLICIES:
            acc = [
                groups[g]["accuracy"] for g in ("predict", "separate", "one", "within")
            ]
            groups.update(
                accuracy=mean(acc),
                balanced=mean([*acc[:2], mean(acc[2:])]),
                passed=matching.reaches(min(acc), 0.8)
                and all(
                    matching.reaches(groups[g]["delta"], -0.01 if t == "self" else 0.02)
                    for g, t in selection.TRUTH.items()
                ),
            )
    result["advantage"] = matching.reaches(
        result["fields"]["accuracy"]
        - max(result[m]["accuracy"] for m in ("flat", "free")),
        0.10,
    )
    return result


def run(request):
    def ask(key, body):
        body["options"]["num_ctx"] = 2048
        return request(key, body)

    rows = [
        row
        for j, (layout, rule) in enumerate(prior.library().items())
        for style in range(2)
        for row in trials(ask, layout, style, rule, (j + style) % 2)
    ]
    return dict(archive=prior.ARCHIVE, rows=rows, summary=summarize(rows))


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
