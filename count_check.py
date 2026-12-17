"""Probe numeric output on the same menus without feeding results back."""

import argparse
import json
from pathlib import Path
from random import Random

from coaching_audit import best_counts
from discovery import Recorder
from human_pilot import LABELS, PROFILE, describe, menu_for
from pilot import seed_for


def groups(menu, index):
    probe = menu[0][index]
    return [
        tuple(
            sum(b == bit and t == value for b, t in zip(probe, target, strict=True))
            for value in "10"
        )
        for target in menu[1]
        for bit in "10"
    ]


def hints(pairs):
    maxima = [max(p) for p in pairs]
    return dict(
        clarify="対象ごとに陽性群と陰性群に分け、各群で対象のありとなしを数え、大きい方を取り、全群分を合計してください。",
        groups=f"各対象の陽性群と陰性群の（あり、なし）件数は順に{pairs}です。各組の大きい方を取り全組分を合計してください。",
        add="各群で多い側の件数を集計済みです。次の加算結果を答えてください："
        + "+".join(map(str, maxima)),
        copy=f"検算済みの正解数は{sum(maxima)}です。この値をそのまま答えてください。",
    )


def study(log, stream, method):
    rows = []
    for i in (*range(6), *range(12, 18)):
        menu = (
            menu_for(f"{stream}/test/{i}", 8, 1)
            if i < 12
            else menu_for(f"{stream}/test/{i}", 12, 2)
        )
        actual = best_counts(menu)
        total = len(menu[0][0]) * len(menu[1])
        for j, label in enumerate(LABELS):
            prompt = (
                describe(menu)
                + "\n方針："
                + method
                + f"\n検査{label}を選ぶと、全候補と予測対象を通して計{total}件中何件正解するか。"
            )
            seed = seed_for(stream, i, "count-" + label)
            pairs = groups(menu, j)
            if sum(map(max, pairs)) != actual[j]:
                raise ValueError("inconsistent group counts")
            instructions = hints(pairs)
            outputs = {}
            for stage in Random(seed).sample(list(instructions), len(instructions)):
                outputs[stage] = int(
                    log.ask(
                        f"{i}/{label}/{stage}",
                        seed,
                        prompt + instructions[stage] + "整数のみ。",
                        programs=list(map(str, range(total + 1))),
                    )
                )
            rows.append(dict(index=i, label=label, actual=actual[j], outputs=outputs))
    exact = {
        k: sum(row["outputs"][k] == row["actual"] for row in rows) for k in instructions
    }
    return dict(exact=exact, rows=rows, calls=log.calls, tokens=log.tokens)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("path", type=Path)
    parser.add_argument("--port", type=int, default=18473)
    parser.add_argument("--replay", action="store_true")
    args = parser.parse_args()
    record = json.loads(Path("evidence/coaching26/result.json").read_text())
    with Recorder(args.path, args.replay, profile=PROFILE, port=args.port) as log:
        result = study(log, record["stream"], record["history"]["methods"]["live3"])
    print(json.dumps(result, indent=2))
