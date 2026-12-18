"""Separate choosing a distinguishing experiment from eliminating a hypothesis."""

import argparse
import json
from collections import Counter
from itertools import product
from pathlib import Path
from random import Random

import applicability
import induction
import simplification as prior
from human_pilot import PROFILE
from pilot import Ollama, seed_for

ARMS = ("rules", "table")
ORDERS = ("XY", "YX")


def collect(ask, i, b, arm, swap):
    names = ORDERS[swap]
    rules = dict(zip(names, (b.seed, b.broad), strict=True))
    intro = "\n".join(
        [
            "4桁の規則は0と1の桁で一致が必要で、*の桁はどちらでもよい。全条件を満たすときだけ成功します。",
            "過去の記録",
            *(x + " " + prior.label(v) for x, v in b.records.items()),
            "次の二つの仮説のうち一方が正しいです。",
            "X " + rules["X"],
            "Y " + rules["Y"],
        ]
    )

    def line(x):
        if arm == "rules":
            return x
        return (
            x
            + " "
            + " ".join(
                k + "予測 " + prior.label(prior.match(rules[k], x)) for k in "XY"
            )
        )

    def answer(mode, case, text):
        return applicability.answer(
            ask,
            f"choice37/{i}/{arm}/{swap}/{mode}/{case}",
            intro + "\n" + text,
            list("ABC" if mode == "query" else "XYZ"),
            seed_for("choice37", i, mode),
        )

    queries = []
    for r in range(3):
        menu = b.probes[r:] + b.probes[:r]
        msg = "一回で二つの仮説を区別できる追加実験を選んでください。記号だけで回答。\n"
        queries.append(
            answer(
                "query",
                r,
                msg
                + "\n".join(
                    k + " " + line(x) for k, x in zip("ABC", menu, strict=True)
                ),
            )
        )
    responses = {}
    for x in b.probes:
        for v in sorted({prior.match(rule, x) for rule in rules.values()}):
            msg = "追加実験 " + line(x) + "\n観察結果 " + prior.label(v) + "\n"
            msg += "観察と矛盾する仮説だけを棄却し、残る仮説を答えてください。XはXのみ、YはYのみ、Zは両方が残る場合です。記号だけで回答。"
            case = x + str(int(v))
            responses[case] = answer("update", case, msg)
    return dict(queries=queries, responses=responses)


def learn(ask):
    blocks = []
    for i, b in enumerate(prior.blocks()):
        block = {arm: {} for arm in ARMS}
        schedule = list(product(ARMS, range(2)))
        Random(f"choice37/{i}").shuffle(schedule)
        for arm, swap in schedule:
            block[arm][str(swap)] = collect(ask, i, b, arm, swap)
        blocks.append(block)
    return dict(blocks=blocks, sha256=induction.digest(blocks))


def score(b, d, names):
    responses = d["responses"]
    chosen = [
        b.probes[("ABC".index(a) + r) % 3] if a else None
        for r, a in enumerate(d["queries"])
    ]
    selected = chosen.count(b.informative)
    narrow = responses[b.informative + "0"] == names[0]
    broad = responses[b.informative + "1"] == names[1]
    both = narrow and broad
    return dict(
        selected=selected,
        narrow=int(narrow),
        broad=int(broad),
        decisive=narrow + broad,
        both=int(both),
        ambiguous=sum(
            responses[x + "0"] == "Z" for x in b.probes if x != b.informative
        ),
        joint=selected * both,
        invalid=d["queries"].count(None) + list(responses.values()).count(None),
    )


def passes(c):
    return (
        c["selected"] / 576 >= 0.60
        and c["both"] / 192 >= 0.60
        and c["ambiguous"] / 384 >= 0.80
        and c["joint"] / 576 >= 0.40
    )


def transfer(archive):
    if induction.digest(archive["blocks"]) != archive["sha256"]:
        raise ValueError("changed choices")
    rows = []
    summary = {}
    for b, block in zip(prior.blocks(), archive["blocks"], strict=True):
        rows.append(
            {
                arm: [
                    score(b, block[arm][str(s)], names)
                    for s, names in enumerate(ORDERS)
                ]
                for arm in ARMS
            }
        )
    for arm in ARMS:
        counts = Counter()
        for row in rows:
            for c in row[arm]:
                counts.update(c)
        summary[arm] = dict(**counts, advance=passes(counts))
    return dict(sha256=archive["sha256"], rows=rows, summary=summary)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("phase", choices=("learn", "transfer"))
    parser.add_argument("root", type=Path)
    parser.add_argument("--port", type=int, default=18473)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--replay", action="store_true")
    mode.add_argument("--resume", type=Path)
    args = parser.parse_args()
    if args.phase == "transfer":
        result = transfer(json.loads((args.root / "learn.json").read_text()))
    else:
        model = None if args.replay else Ollama(args.port, PROFILE[0])
        if model and (model.version, model.runtime) != PROFILE[1:]:
            raise ValueError("model mismatch")
        with (args.root / "learn.jsonl").open("r" if args.replay else "x") as log:
            result = induction.record(
                log, model, learn, args.resume.read_text() if args.resume else ""
            )
    print(json.dumps(result, indent=2, sort_keys=True, ensure_ascii=False))


if __name__ == "__main__":
    main()
