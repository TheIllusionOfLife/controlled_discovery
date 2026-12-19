"""Test whether disclosing counterexamples improves learned applicability rules."""

import argparse
import json
from itertools import product
from pathlib import Path
from random import Random

import induction
from execution import payload
from human_pilot import PROFILE
from pilot import Ollama, seed_for

ARMS = ("review", "count", "errors")
TOOLS = ("甲", "乙")
PATTERNS = ["".join(p) for p in product("01*", repeat=3)]
HISTORIES = tuple(product(range(4), range(8)))


def parse(text, reason):
    if reason != "stop":
        return None

    def pair(items):
        rule = dict(items)
        if (
            len(items) == 2
            and set(rule) == set(TOOLS)
            and all(v in PATTERNS for v in rule.values())
        ):
            return rule

    try:
        result = json.loads(text, object_pairs_hook=pair)
    except json.JSONDecodeError:
        return None
    return result if isinstance(result, dict) else None


def code(bits):
    return "".join(map(str, bits))


def matches(rule, bits):
    return "".join(
        k
        for k in TOOLS
        if all(c in ("*", b) for c, b in zip(rule[k], code(bits), strict=True))
    )


def errors(rule, records):
    wrong = []
    for bits, label in records.items():
        predicted = matches(rule, bits) or "なし"
        actual = label if label in TOOLS else "なし"
        if predicted != actual:
            wrong.append(f"{code(bits)} 予測={predicted} 実績={actual}")
    return wrong


def decide(rule, bits):
    answer = matches(rule, bits) if rule else ""
    return answer if answer in TOOLS else "自力"


def request(records, seed, arm, previous):
    lines = [
        "甲、乙の手順がそれぞれ成功する条件を推定してください。",
        "依頼は3桁です。左から指標(0正答率/1識別率)、対象(0両鉱物/1第一のみ)、集団(0全地層/1第一を含む層のみ)。",
        "各手順の規則は3文字です。各桁で0と1は一致が必要、*はどちらでもよい。全桁が条件を満たすときだけその手順は成功します。",
        "過去の依頼と成功した手順（なしは両方失敗）：",
        *(code(b) + " " + (a if a in TOOLS else "なし") for b, a in records.items()),
    ]
    if arm != "initial":
        if previous is None:
            lines.append("前案は形式不正。")
        else:
            lines.append(
                "前案 " + json.dumps(previous, ensure_ascii=False, sort_keys=True)
            )
            if arm != "review":
                wrong = errors(previous, records)
                lines.append(f"不一致件数 {len(wrong)}/6")
                if arm == "errors":
                    lines.append("不一致一覧")
                    lines.extend(wrong)
        lines.append("前案を全記録と照合し、誤りがあれば修正してください。")
    lines.append(
        "全記録を説明し新しい依頼にも使える規則を、甲と乙をキーとするJSONだけで答えてください。"
    )
    body = payload("\n".join(lines), seed)
    body["options"].update(num_predict=64, num_ctx=2048)
    body["format"] = dict(
        type="object",
        properties={k: dict(type="string", enum=PATTERNS) for k in TOOLS},
        required=list(TOOLS),
        additionalProperties=False,
    )
    return body


def learn(ask):
    rules = {}
    for fold, w in HISTORIES:
        key = f"{fold}/{w}"
        records = induction.history(induction.WORLDS[w], fold, "true")

        def propose(arm, step, prev):
            body = request(records, seed_for("revision35", fold, step), arm, prev)
            return parse(*ask(f"revision35/{key}/{arm}/{step}", body))

        first = propose("initial", 0, None)
        accepted = first if first and not errors(first, records) else None
        rules[key] = {"initial": accepted}
        for arm in Random("revision35/" + key).sample(ARMS, len(ARMS)):
            prev = first
            rules[key][arm] = accepted
            for step in (1, 2):
                prev = propose(arm, step, prev)
                if prev and not errors(prev, records) and rules[key][arm] is None:
                    rules[key][arm] = prev
    return dict(rules=rules, sha256=induction.digest(rules))


def advance(counts):
    return all(
        sum(counts["errors"]) - sum(counts[arm]) >= 7
        and sum(x > y for x, y in zip(counts["errors"], counts[arm], strict=True)) >= 6
        for arm in ("review", "count")
    )


def transfer(archive):
    rules = archive["rules"]
    if induction.digest(rules) != archive["sha256"]:
        raise ValueError("changed memory")
    rows = []
    for fold, w in HISTORIES:
        world = induction.WORLDS[w]
        records = induction.history(world, fold, "true")
        saved = rules[f"{fold}/{w}"]
        if set(saved) != {"initial", *ARMS}:
            raise ValueError("missing conditions")
        for rule in saved.values():
            if rule is not None and (
                parse(json.dumps(rule), "stop") is None or errors(rule, records)
            ):
                raise ValueError("unverified rule")
        for bits in induction.split(fold)[1]:
            actions = {k: decide(rule, bits) for k, rule in saved.items()}
            actions.update(minimal=induction.minimal(records, bits), direct="自力")
            rows.append(
                dict(
                    fold=fold,
                    world=w,
                    index=induction.CASES.index(bits),
                    truth=induction.outcome(world, bits, True),
                    actions=actions,
                )
            )
    counts = {
        arm: [
            sum(r["actions"][arm] == r["truth"] for r in rows if r["world"] == w)
            for w in range(8)
        ]
        for arm in rows[0]["actions"]
    }
    summary = {
        arm: dict(accuracy=sum(c) / len(rows), correct_by_world=c)
        for arm, c in counts.items()
    }
    summary["advance"] = advance(counts)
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
