"""Verify answer meanings from the two printed histories and study 41 responses."""

import json
import sys
from collections import Counter, defaultdict
from itertools import product
from pathlib import Path

from memory_action_audit import LABELS, display, read

SOURCE = Path(__file__).parent / "evidence/contradiction41"
FLAGS = {"Xのみ": "X", "Yのみ": "Y", "なし": "N"}
WIDTH = {"code": 9, "name": 3, "menu": 3}


def lines(e):
    return e["body"]["messages"][0]["content"].splitlines()


def decode(events, old):
    answers = defaultdict(dict)
    stats = Counter()
    away = Counter()
    groups = defaultdict(list)
    frequencies = defaultdict(Counter)
    for e in events:
        _, kind, i, note, n = e["key"].split("/")
        r = int(n)
        key = (i, note)
        if r in answers[kind, key]:
            raise ValueError("duplicate request")
        msg = lines(e)
        ref = old[
            f"conflict41/update/{i}/{note}/direct/{r}"
            if kind == "raw"
            else f"only41/{i}/{note}/{r // 3}"
        ]
        original = lines(ref)
        evidence = msg[:-4] if kind in ("code", "schema", "menu") else msg[:-1]
        if e["body"]["options"] != ref["body"]["options"] or evidence != original[:-4]:
            raise ValueError("changed evidence or settings")
        try:
            chosen = json.loads(e["response"])
        except ValueError:
            chosen = None
        if e["reason"] != "stop" or chosen not in e["body"]["format"]["enum"]:
            chosen = None
        if kind in ("code", "schema"):
            menu = dict(line.split() for line in msg[-3:])
            if menu != dict(line.split() for line in original[-3:]):
                raise ValueError("changed assignment")
            answer = menu.get(chosen)
            if kind == "code":
                groups["stable_moving_lines", key, tuple(sorted(menu.items()))].append(
                    answer
                )
                groups["stable_relabeling", key, tuple(menu.values())].append(answer)
                first = next(iter(menu))
                stats["letter"] += chosen == "A"
                stats["first"] += chosen == first
                if first != "A":
                    category = {first: "first", "A": "letter", None: "invalid"}
                    away[category.get(chosen, "other")] += 1
                if r % 3 == 0:
                    if e["body"] != ref["body"]:
                        raise ValueError("changed reference")
                    stats["repeat"] += answer == display(ref)[1]
            elif msg != original:
                raise ValueError("changed schema control prompt")
        else:
            answer = chosen
        frequencies[kind][answer or "invalid"] += 1
        answers[kind, key][r] = LABELS.get(answer)
    if len(events) != 1022:
        raise ValueError("incomplete requests")
    if len(groups) != 276 or any(len(v) != 3 for v in groups.values()):
        raise ValueError("unbalanced menus")
    for (metric, _, _), values in groups.items():
        stats[metric] += None not in values and len(set(values)) == 1
    return answers, stats, away, frequencies


def surviving(block):
    return {p[0] for p in block[:2] if p.split()[1] == block[2].split()[1]}


def histories(old, answers):
    flags = {}
    for e in old.values():
        if "/check/" in e["key"]:
            flags[tuple(lines(e)[1:4]), int(e["key"][-1])] = FLAGS[display(e)[1]]
    controls = []
    pairs = defaultdict(dict)
    for e in old.values():
        if "/direct/" not in e["key"]:
            continue
        _, _, i, case, _, r = e["key"].split("/")
        key = i, case
        answers["prior", key][int(r)] = LABELS[display(e)[1]]
        if r != "0":
            continue
        first, second = tuple(lines(e)[1:4]), tuple(lines(e)[5:8])
        kept = "".join(sorted(surviving(first) & surviving(second)))
        cases = [
            (i, flags[first, a] + flags[second, b])
            for a, b in product(range(3), repeat=2)
        ]
        if len(surviving(second)) == 2:
            controls.append((kept, key, cases))
        else:
            pairs[i, second[:2]][kept] = (key, cases)
    return controls, pairs


def count_histories(kind, answers, controls, pairs):
    raw = kind in ("raw", "prior")
    stats = Counter()
    for goal, key, labels in controls:
        for k in [key] if raw else labels:
            stats["ambiguous" if goal == "XY" else "preserve"] += list(
                answers[kind, k].values()
            ).count(goal)
    for branches in pairs.values():
        x, y = branches["X"], branches["Y"]
        for a, b in [(x[0], y[0])] if raw else zip(x[1], y[1], strict=True):
            for r in range(WIDTH.get(kind, 3)):
                u, v = answers[kind, a][r], answers[kind, b][r]
                stats["pairs"] += (u, v) == ("X", "Y")
                stats["same"] += u is not None and u == v
                stats["single"] += (u == "X") + (v == "Y")
    return stats


def audit(events, result):
    old = {
        e["key"]: e
        for file in ("only.jsonl", "learn.jsonl")
        for e in read(SOURCE / file)
    }
    answers, stats, away, frequencies = decode(events, old)
    controls, pairs = histories(old, answers)
    report = {}
    for kind in (*WIDTH, "raw", "prior"):
        counts = count_histories(kind, answers, controls, pairs)
        raw = kind in ("raw", "prior")
        row = Counter()
        for (arm, key), values in answers.items():
            if arm != kind:
                continue
            i, note = key
            choices = list(values.values())
            row["consistent"] += len(set(choices)) == 1 and None not in choices
            row["invalid"] += choices.count(None)
            if not raw:
                goal = "".join(sorted(set("XY") - set(note)))
                row["correct"] += choices.count(goal)
                if note == "NY":
                    row["pairs"] += sum(
                        v == "X" and answers[kind, (i, "NX")][r] == "Y"
                        for r, v in values.items()
                    )
        if raw:
            row.update(counts)
            if kind == "prior":
                report["prior_raw"] = row
                continue
            report["raw_single"] = row.pop("single")
            report["raw_same"] = row.pop("same")
        else:
            row["pair_rate"] = row["pairs"] / (8 * WIDTH[kind])
            row["own"] = counts
            if kind == "code":
                row.update({k: stats[k] for k in ("first", "letter")})
        if dict(row) != result[kind]:
            raise ValueError(f"incorrect {kind} result")
    changed = sum(
        v != answers["code", key][0]
        for (kind, key), values in answers.items()
        if kind == "schema"
        for v in values.values()
    )
    name, code = result["name"], result["code"]
    passed = (
        name["pairs"] >= 20
        and 3 * name["pairs"] - code["pairs"] >= 8
        and all(3 * name["own"][k] >= code["own"][k] for k in ("preserve", "ambiguous"))
    )
    if passed != result["advance"] or changed != result["schema_changed"]:
        raise ValueError("incorrect decision or schema effect")
    return dict(
        **report,
        repeat=stats["repeat"],
        away=away,
        frequencies=frequencies,
        stable_moving_lines=stats["stable_moving_lines"],
        stable_relabeling=stats["stable_relabeling"],
    )


if __name__ == "__main__":
    root = Path(sys.argv[1])
    events = read(root / "learn.jsonl")
    report = audit(events, json.loads((root / "transfer.json").read_text()))
    report.update(
        calls=len(events),
        input_tokens=sum(e["input_tokens"] for e in events),
        output_tokens=sum(e["output_tokens"] for e in events),
        max_tokens=max(e["input_tokens"] + e["output_tokens"] for e in events),
        reasons=Counter(e["reason"] for e in events),
    )
    print(json.dumps(report, ensure_ascii=False, sort_keys=True, indent=2))
