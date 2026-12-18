"""Do models keep compatible hypotheses and spend a measurement only when needed?"""

import argparse
import json
from itertools import product
from pathlib import Path
from random import Random
from statistics import mean

import applicability
import induction
from human_pilot import PROFILE
from pilot import Ollama, seed_for

WORDS = (("失敗", "成功"), ("青", "赤"))
ORDERS = ("XY", "YX")
STATES = [
    (v, o, x, y, a) for v, o, x, y, a in product(range(2), repeat=5) if a in (x, y)
]
ARMS = ("joint", "separate")


def rotate(items, i):
    return items[i:] + items[:i]


def layouts(n):
    return [
        rotate(list(zip("ABC"[:n], rotate(list(range(n)), k), strict=True)), r)
        for k, r in product(range(n), repeat=2)
    ]


def context(state):
    v, o, x, y, a = state
    return "\n".join(
        [
            "仮説Xと仮説Yの一方が正しいです。予測と観察に誤差はありません。",
            *(k + "の予測 " + WORDS[v][dict(X=x, Y=y)[k]] for k in ORDERS[o]),
            "観察結果 " + WORDS[v][a],
        ]
    )


def choose(ask, key, question, lines, seed):
    msg = question + "\n記号だけで回答。\n" + "\n".join(k + " " + s for k, s in lines)
    answer = applicability.answer(
        ask, "defer38/" + key, msg, sorted(k for k, _ in lines), seed
    )
    return answer


def measures(ask, state, sign, optional):
    v, o = state[:2]
    if optional:
        intro = context(state) + "\n"
        goal = "既に一方に絞れる場合は終了し、まだ両方が残る場合だけ一回で区別できる追加実験を選んでください。"
        key = f"optional/{STATES.index(state)}/{sign}"
    else:
        intro = "仮説Xと仮説Yが両方残っています。予測と観察に誤差はありません。\n"
        goal = "一回で区別できる追加実験を選んでください。"
        key = f"forced/{v}/{o}/{sign}"
    question = (
        intro + goal + "\n追加実験の予測は左から" + "、".join(ORDERS[o]) + "です。"
    )
    pairs = [(0, 0), (1, 1), (sign, 1 - sign)]
    menu = [
        " ".join(WORDS[v][dict(zip("XY", pair, strict=True))[k]] for k in ORDERS[o])
        for pair in pairs
    ]
    if optional:
        menu.append("終了")
    return [
        choose(
            ask,
            f"{key}/{r}",
            question,
            list(zip("ABCD"[: len(menu)], rotate(menu, r), strict=True)),
            seed_for("probe38", v, o),
        )
        for r in range(len(menu))
    ]


def retain(ask, i, kind):
    base = context(STATES[i]) + "\n観察結果と予測が矛盾する仮説だけを棄却してください。"
    if kind == "joint":
        question = base + "残る仮説を選んでください。"
        options = ["Xのみ", "Yのみ", "両方"]
    else:
        question = base + f"仮説{kind}を残すか棄却するか選んでください。"
        options = ["残す", "棄却"]
    return [
        choose(
            ask,
            f"{kind}/{i}/{r}",
            question,
            [(letter, options[j]) for letter, j in layout],
            seed_for("keep38", i),
        )
        for r, layout in enumerate(layouts(len(options)))
    ]


def learn(ask):
    rows = []
    for i, state in enumerate(STATES):
        order = Random(f"defer38/{i}").sample(["joint", "X", "Y"], 3)
        row = {k: retain(ask, i, k) for k in order}
        row["optional"] = [measures(ask, state, s, True) for s in range(2)]
        rows.append(row)
    forced = {
        f"{v}/{o}/{s}": measures(ask, (v, o), s, False)
        for v, o, s in product(range(2), repeat=3)
    }
    data = dict(rows=rows, forced=forced)
    return dict(**data, sha256=induction.digest(data))


def survivors(row, arm):
    def decode(kind, n):
        return [
            dict(layout).get(answer)
            for layout, answer in zip(layouts(n), row[kind], strict=True)
        ]

    if arm == "joint":
        return [
            ("X", "Y", "XY")[j] if j is not None else None for j in decode("joint", 3)
        ]
    return [
        None if None in (x, y) else ("X" if x == 0 else "") + ("Y" if y == 0 else "")
        for x, y in zip(decode("X", 2), decode("Y", 2), strict=True)
    ]


def actions(answers):
    return [
        (r + "ABCD".index(a)) % len(answers) if a else None
        for r, a in enumerate(answers)
    ]


def retention(data, arm):
    choices = {
        state: survivors(row, arm)
        for state, row in zip(STATES, data["rows"], strict=True)
    }
    decisive = []
    ambiguous = []
    chains = []
    for (v, o, x, y, a), kept in choices.items():
        if x != y:
            decisive.extend(k == ("X" if x == a else "Y") for k in kept)
            continue
        ambiguous.extend(k == "XY" for k in kept)
        for s in range(2):
            menu = actions(data["forced"][f"{v}/{o}/{s}"])
            after_x = choices[v, o, s, 1 - s, s]
            after_y = choices[v, o, s, 1 - s, 1 - s]
            chains.extend(
                k == "XY" and m == 2 and hx == "X" and hy == "Y"
                for m in menu
                for k, hx, hy in zip(kept, after_x, after_y, strict=True)
            )
    return dict(
        ambiguous=mean(ambiguous),
        decisive=mean(decisive),
        chain=mean(chains),
        balanced=(mean(ambiguous) + mean(decisive)) / 2,
    )


def transfer(archive):
    if (
        induction.digest({k: archive[k] for k in ("rows", "forced")})
        != archive["sha256"]
    ):
        raise ValueError("changed responses")
    probe = []
    stop = []
    for (_, _, x, y, _), row in zip(STATES, archive["rows"], strict=True):
        for menu in row["optional"]:
            if x == y:
                probe.extend(a == 2 for a in actions(menu))
            else:
                stop.extend(a == 3 for a in actions(menu))
    forced = mean(a == 2 for menu in archive["forced"].values() for a in actions(menu))
    joint, separate = [retention(archive, k) for k in ARMS]
    improved = (
        separate["ambiguous"] >= 0.8
        and separate["decisive"] >= 0.8
        and separate["balanced"] >= joint["balanced"] + 0.1 - 1e-12
    )
    return dict(
        sha256=archive["sha256"],
        joint=joint,
        separate=separate,
        improved=improved,
        optional=dict(
            stop=mean(stop), probe=mean(probe), balanced=(mean(stop) + mean(probe)) / 2
        ),
        forced=forced,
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
