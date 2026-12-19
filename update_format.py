"""Cross response labels and positions, then request surviving hypotheses by name."""

import argparse
import json
from collections import Counter
from copy import deepcopy
from pathlib import Path
from random import Random

import contradiction
import deferral
import induction
import memory_action
from human_pilot import PROFILE
from memory_action_audit import LABELS, read
from pilot import Ollama

ROOT = Path(__file__).parent / "evidence/contradiction41"
NAMES = list(LABELS)
SIZES = {"code": 9, "schema": 2, "menu": 3, "name": 3}


def request(ask, body, kind, history, r):
    body = deepcopy(body)
    message = body["messages"][0]
    lines = message["content"].splitlines()[:-3]
    if kind in ("code", "schema"):
        layout = deferral.layouts(3)[r if kind == "code" else 0]
        options = {k: NAMES[j] for k, j in layout}
        lines.extend(k + " " + v for k, v in options.items())
        body["format"]["enum"] = deferral.rotate(
            list("ABC"), 0 if kind == "code" else r + 1
        )
    else:
        lines[-1] = lines[-1].replace("記号だけで回答。", "残る仮説名だけで回答。")
        if kind == "menu":
            lines.extend(deferral.rotate(NAMES, r))
        options = {k: k for k in NAMES}
        body["format"]["enum"] = deferral.rotate(NAMES, 0 if kind == "menu" else r)
    message["content"] = "\n".join(lines)
    text, reason = ask(f"format42/{kind}/{history}/{r}", body)
    if reason == "stop":
        try:
            value = json.loads(text)
        except ValueError:
            return None
        if isinstance(value, str) and value in options:
            return LABELS[options[value]]
    return None


def learn(ask):
    source = json.loads((ROOT / "learn.json").read_text())
    contradiction.transfer(source)
    rows = {}
    raw = {}
    for event in read(ROOT / "only.jsonl"):
        _, i, note, r = event["key"].split("/")
        if r != "0":
            continue
        key = f"{i}/{note}"
        row = {kind: [None] * n for kind, n in SIZES.items()}
        tasks = [(k, j) for k, n in SIZES.items() for j in range(n)]
        Random("format42/" + key).shuffle(tasks)
        for kind, j in tasks:
            row[kind][j] = request(ask, event["body"], kind, key, j)
        rows[key] = row
    for event in read(ROOT / "learn.jsonl"):
        if not event["key"].endswith("/direct/0"):
            continue
        _, _, i, case, _, _ = event["key"].split("/")
        key = f"{i}/{case}"
        raw[key] = [request(ask, event["body"], "raw", key, r) for r in range(3)]
    if len(rows) != 46 or len(raw) != 80:
        raise ValueError("incomplete inputs")
    record = dict(rows=rows, raw=raw, prior=source["sha256"])
    return dict(**record, sha256=induction.digest(record))


def stable(answers):
    return None not in answers and len(set(answers)) == 1


def summaries(rows, kind, source):
    n = SIZES[kind]
    stats = Counter()
    layouts = deferral.layouts(3)
    for key, row in rows.items():
        i, note = key.split("/")
        values = row[kind]
        target = "".join(k for k in "XY" if k not in note)
        stats["consistent"] += stable(values)
        stats["invalid"] += values.count(None)
        stats["correct"] += values.count(target)
        if note == "NX":
            other = rows[i + "/NY"][kind]
            stats["pairs"] += sum(
                a == "Y" and b == "X" for a, b in zip(values, other, strict=True)
            )
        if kind == "code":
            for layout, value in zip(layouts, values, strict=True):
                stats["letter"] += value == LABELS[NAMES[dict(layout)["A"]]]
                stats["first"] += value == LABELS[NAMES[layout[0][1]]]
    # Each block of three final answers uses one rotation of the letter mapping.
    totals = Counter()
    for start in range(0, n, 3):
        data = deepcopy(source)
        for history, variants in data["answers"].items():
            i = history.split("/")[0]
            for note in variants:
                if note not in ("direct", "??"):
                    variants[note] = rows[i + "/" + note][kind][start : start + 3]
        totals.update(contradiction.summarize(data)["own"])
    return dict(
        **stats,
        pair_rate=stats["pairs"] / (8 * n),
        own=totals,
    )


def raw_scores(raw):
    stats = Counter()
    for history, answers in raw.items():
        i, case = history.split("/")
        state = deferral.STATES[int(i)]
        stats["consistent"] += stable(answers)
        stats["invalid"] += answers.count(None)
        if case[0] == case[1]:
            truth = memory_action.truth(state)
            stats["ambiguous" if truth == "XY" else "preserve"] += answers.count(truth)
        elif case[0] == case[2]:
            other = raw[i + "/" + case[:2] + case[1]]
            stats["pairs"] += sum(
                x == "X" and y == "Y" for x, y in zip(answers, other, strict=True)
            )
    return stats


def transfer(data):
    source = json.loads((ROOT / "learn.json").read_text())
    contradiction.transfer(source)
    if (
        data["prior"] != source["sha256"]
        or induction.digest({k: data[k] for k in ("rows", "raw", "prior")})
        != data["sha256"]
    ):
        raise ValueError("changed archive")
    result = {k: summaries(data["rows"], k, source) for k in ("code", "menu", "name")}
    code, name = result["code"], result["name"]
    result["advance"] = (
        name["pair_rate"] >= 0.8
        and name["pair_rate"] - code["pair_rate"] >= 0.1
        and all(3 * name["own"][k] >= code["own"][k] for k in ("ambiguous", "preserve"))
    )
    result["raw"] = raw_scores(data["raw"])
    result["schema_changed"] = sum(
        a != row["code"][0] for row in data["rows"].values() for a in row["schema"]
    )
    result["sha256"] = data["sha256"]
    return result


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
    print(json.dumps(result, sort_keys=True, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
