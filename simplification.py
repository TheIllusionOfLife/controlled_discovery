"""Test model simplification and one-shot disambiguation on paired worlds."""

import argparse
import json
from dataclasses import dataclass
from itertools import product
from pathlib import Path
from random import Random
from statistics import mean

import applicability
import induction
import revision
from human_pilot import PROFILE
from pilot import Ollama, seed_for

PATTERNS = ["".join(bits) for bits in product("01*", repeat=4)]
LETTERS = list("ABC")
INSTRUCTIONS = {
    "review": "全記録と照合し、新しい入力に使う前案を見直してください。",
    "simplify": "全記録と矛盾しない範囲で、不要な条件をできる限り外して * に置き換え、前案を単純化してください。",
}
PRIOR = Path(__file__).parent / "evidence/revision35/learn.json"


@dataclass
class Block:
    seed: str
    broad: str
    records: dict
    probes: list
    informative: str
    test: str


def match(rule, x):
    return all(a == "*" or a == b for a, b in zip(rule, x, strict=True))


def replace(s, i, c):
    return s[:i] + c + s[i + 1 :]


def blocks():
    result = []
    for seed in PATTERNS:
        if seed.count("*") != 1:
            continue
        axes = [i for i, c in enumerate(seed) if c != "*"]
        for drop in axes:
            rng = Random(f"twins36/{seed}/{drop}")
            base = [seed.replace("*", c) for c in "01"]
            rng.shuffle(base)

            def neighbors(x):
                return {i: replace(x, i, str(1 - int(x[i]))) for i in axes}

            check = neighbors(base[0])
            probes = neighbors(base[1])
            train = base + [check[i] for i in axes if i != drop]
            rng.shuffle(train)
            menu = list(probes.values())
            rng.shuffle(menu)
            result.append(
                Block(
                    seed,
                    replace(seed, drop, "*"),
                    {x: x in base for x in train},
                    menu,
                    probes[drop],
                    check[drop],
                )
            )
    return result


def prior_pairs():
    archive = json.loads(PRIOR.read_text())
    if induction.digest(archive["rules"]) != archive["sha256"]:
        raise ValueError("changed prior")
    return {k: v["errors"] for k, v in archive["rules"].items() if v["errors"]}


def prior_records(key):
    fold, w = map(int, key.split("/"))
    return induction.history(induction.WORLDS[w], fold, "true")


def revisit(ask):
    proposals = {}
    for key, pair in prior_pairs().items():
        proposals[key] = {}
        for arm, instruction in INSTRUCTIONS.items():
            body = revision.request(
                prior_records(key), seed_for("prior36", key), "review", pair
            )
            lines = body["messages"][0]["content"].splitlines()
            lines[-2] = instruction
            body["messages"][0]["content"] = "\n".join(lines)
            proposals[key][arm] = revision.parse(*ask(f"prior36/{key}/{arm}", body))
    return proposals


def label(value):
    return "成功" if value else "失敗"


def collect(ask, i, b):
    intro = "\n".join(
        [
            "ある手順の成否は4桁の規則で決まります。0と1はその桁の一致が必要で、*はどちらでもよい。全条件を満たすときだけ成功します。",
            "前案 " + b.seed,
            *(x + " " + label(v) for x, v in b.records.items()),
        ]
    )

    def answer(mode, suffix, text, options):
        return applicability.answer(
            ask,
            f"twins36/{i}/{mode}/{suffix}",
            intro + "\n" + text,
            options,
            seed_for("twins36", i, mode == "query"),
        )

    choices = []
    for r in range(3):
        menu = b.probes[r:] + b.probes[:r]
        question = "前案に不要な条件があるかを調べます。記録に合う規則を最もよく区別できる追加実験を一つ選び、記号だけで回答。\n"
        choice = answer(
            "query",
            r,
            question
            + "\n".join(f"{k} {x}" for k, x in zip(LETTERS, menu, strict=True)),
            LETTERS,
        )
        choices.append(menu[LETTERS.index(choice)] if choice else None)
    ending = "\n4文字の規則だけで回答。"
    plain = {
        arm: answer(arm, 0, msg + ending, PATTERNS) for arm, msg in INSTRUCTIONS.items()
    }
    observed = {}
    for x in b.probes:
        for value in sorted({match(p, x) for p in (b.seed, b.broad)}):
            row = x + " " + label(value)
            msg = "追加観察 " + row + "\n" + INSTRUCTIONS["simplify"]
            observed[row] = answer(
                "observe", x + str(int(value)), msg + ending, PATTERNS
            )
    return dict(choices=choices, plain=plain, observed=observed)


def learn(ask):
    data = dict(
        prior=revisit(ask), blocks=[collect(ask, i, b) for i, b in enumerate(blocks())]
    )
    return dict(**data, sha256=induction.digest(data))


def prior_scores(proposals):
    prior = prior_pairs()
    stats = {}
    for arm in INSTRUCTIONS:
        accepted = changed = correct = gains = losses = 0
        for fold, w in revision.HISTORIES:
            key = f"{fold}/{w}"
            seed = prior.get(key)
            rule = seed
            if seed:
                candidate = proposals[key][arm]
                if candidate and not revision.errors(candidate, prior_records(key)):
                    accepted += 1
                    changed += candidate != seed
                    rule = candidate
            for bits in induction.split(fold)[1]:
                truth = induction.outcome(induction.WORLDS[w], bits, True)
                old = revision.decide(seed, bits) == truth
                new = revision.decide(rule, bits) == truth
                correct += new
                gains += new and not old
                losses += old and not new
        stats[arm] = dict(
            accepted=accepted,
            changed=changed,
            correct=correct,
            gains=gains,
            losses=losses,
        )
    return stats


def evaluate(b, data):
    def assess(probe, plain=None):
        scores = {}
        for name, truth in (("narrow", b.seed), ("broad", b.broad)):
            rule = (
                plain
                if probe is None
                else data["observed"][probe + " " + label(match(truth, probe))]
            )
            scores[name] = int(rule == truth)
            scores[name + "_test"] = int(
                rule is not None and match(rule, b.test) == match(truth, b.test)
            )
        return dict(
            narrow=scores["narrow"],
            broad=scores["broad"],
            exact=(scores["narrow"] + scores["broad"]) / 2,
            both=scores["narrow"] * scores["broad"],
            held_out=(scores["narrow_test"] + scores["broad_test"]) / 2,
        )

    choices = [x or b.probes[r] for r, x in enumerate(data["choices"])]

    def average(menu):
        scores = [assess(x) for x in menu]
        return {k: mean(s[k] for s in scores) for k in scores[0]}

    return dict(
        **{k: assess(None, v) for k, v in data["plain"].items()},
        chosen=average(choices),
        random=average(b.probes),
        diagnostic=assess(b.informative),
    )


def transfer(archive):
    if (
        induction.digest({k: archive[k] for k in ("prior", "blocks")})
        != archive["sha256"]
    ):
        raise ValueError("changed memory")
    rows = [
        evaluate(b, data) for b, data in zip(blocks(), archive["blocks"], strict=True)
    ]
    summary = {
        arm: {k: mean(r[arm][k] for r in rows) for k in rows[0][arm]} for arm in rows[0]
    }
    chosen = summary["chosen"]
    advance = (
        min(chosen["narrow"], chosen["broad"]) >= 0.65
        and chosen["exact"] >= 0.75
        and all(
            chosen["exact"] - summary[a]["exact"] >= 0.10 - 1e-12
            for a in ("random", "simplify")
        )
    )
    return dict(
        sha256=archive["sha256"],
        prior=prior_scores(archive["prior"]),
        rows=rows,
        summary=summary,
        advance=advance,
    )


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
