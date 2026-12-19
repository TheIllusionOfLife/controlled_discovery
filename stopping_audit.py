"""Replay printed actions and filter both observation branches independently."""

import json
import sys
from collections import Counter
from itertools import product
from math import isclose
from pathlib import Path

import deferral
from deferral_audit import action, display
from memory_action_audit import LABELS, previous_events, read


def decode(events):
    previous = {
        e["key"]: e
        for e in read(Path(__file__).parent / "evidence/memory39/learn.jsonl")
    }
    updates = {}
    for key, e in previous.items():
        if "/update/" in key:
            _, _, i, case, u = key.split("/")
            updates[int(i), case, int(u)] = LABELS[display(e)[1]]
    choices = {}
    repeat = invalid = 0
    for event in events:
        _, stage, idx, *args = event["key"].split("/")
        i = int(idx)
        options, answer = display(event)
        invalid += answer is None
        msg = event["body"]["messages"][0]["content"]
        if not msg.startswith(deferral.context(deferral.STATES[i]) + "\n"):
            raise ValueError("changed context")
        if stage == "after":
            case, kept, g = args
            old = previous[f"memory39/update/{i}/{case}/0"]["body"]["messages"][0][
                "content"
            ]
            prefix = old.split("二回の観察")[0]
            if (
                not msg.startswith(prefix + "更新後の判定 ")
                or LABELS.get(msg.splitlines()[8].split()[-1]) != kept
            ):
                raise ValueError("changed second observation or judgment")
            key = (stage, i, case, kept, int(g))
        elif stage == "before":
            key = (stage, i, int(args[0]))
        else:
            s, r = args
            old = previous[f"memory39/act/{i}/none/{s}/{r}"]
            menu, prev = display(old)
            if stage == "joint":
                if event["body"] != old["body"]:
                    raise ValueError("changed joint request")
                repeat += prev == answer
            elif options != {k: v for k, v in menu.items() if v != "終了"}:
                raise ValueError("changed experiment menu")
            key = (stage, i, int(s), int(r))
            answer = action(answer)
        if key in choices:
            raise ValueError("duplicate event")
        choices[key] = answer
    if len(choices) != 1348:
        raise ValueError("incomplete grid")
    return choices, updates, dict(repeat=repeat, invalid=invalid)


def follow_up(c, updates):
    after = {
        key: dict(correct=0, total=0) for key in ("should_stop", "should_continue")
    }
    for (i, case, u), kept in updates.items():
        tie = deferral.STATES[i][2] == deferral.STATES[i][3] and case[0] == case[1]
        group = after["should_continue" if tie else "should_stop"]
        for g in range(4):
            group["total"] += 1
            group["correct"] += c["after", i, case, kept, g] == (
                "継続" if tie else "終了"
            )
    return after


def endpoints(c, updates, i, s):
    cases = [f"{s}{1 - s}{bit}" for bit in (s, 1 - s)]
    paired = finished = same = 0
    for u in range(3):
        answers = [updates[i, case, u] for case in cases]
        same += answers[0] == answers[1]
        if answers != ["X", "Y"]:
            continue
        paired += 1
        finished += sum(
            all(
                c["after", i, case, k, g] == "終了"
                for case, k in zip(cases, "XY", strict=True)
            )
            for g in range(4)
        )
    return paired, finished, same


def audit(events, result):
    c, updates, report = decode(events)
    old = previous_events()
    arms = ("joint", "split", "routed")
    counts = {k: Counter() for k in arms}
    vocab = {k: [Counter(), Counter()] for k in arms}
    paired = {k: dict(gains=0, losses=0) for k in ("probe", "stop")}
    before = Counter(continued=0, stopped=0)
    by_layout = [Counter() for _ in range(4)]
    paired_updates = Counter()
    forced = 0
    for i, (v, o, x, y, a) in enumerate(deferral.STATES):
        tie = x == y
        goal = "probe" if tie else "stop"
        target = "informative" if tie else "stop"
        gates = [c["before", i, g] for g in range(4)]
        for g, gate in enumerate(gates):
            ok = gate == ("継続" if tie else "終了")
            before["continued" if tie else "stopped"] += ok
            by_layout[g][goal] += ok
        if tie:
            outcomes = [endpoints(c, updates, i, s) for s in range(2)]
            for updated, _, same in outcomes:
                paired_updates["correct_both"] += updated
                paired_updates["same_answer"] += same
                paired_updates["other"] += 3 - updated - same
        for s, r in product(range(2), range(4)):
            joint = c["joint", i, s, r]
            pick = c["pick", i, s, r]
            forced += tie and pick == "informative"
            split = [{"継続": pick, "終了": "stop"}.get(k, "invalid") for k in gates]
            routed = [
                pick if display(old[f"defer38/joint/{i}/{j}"])[1] == "両方" else "stop"
                for j in range(9)
            ]
            for choice in split:
                paired[goal]["gains"] += choice == target and joint != target
                paired[goal]["losses"] += choice != target and joint == target
            for arm, decisions in zip(arms, ([joint], split, routed), strict=True):
                acc = counts[arm]
                acc[goal] += decisions.count(target)
                vocab[arm][v][goal] += decisions.count(target)
                if tie:
                    acc["premature"] += decisions.count("stop")
                    for k in ("invalid", "redundant"):
                        acc[k] += decisions.count(k)
                    updated, finished, _ = outcomes[s]
                    acc["updated"] += decisions.count(target) * updated
                    acc["complete"] += decisions.count(target) * finished
    rates = {}
    for arm, n in zip(arms, (64, 256, 576), strict=True):
        acc = counts[arm]
        stats = {k: acc[k] / n for k in ("probe", "premature", "redundant", "invalid")}
        stats.update(
            stop=acc["stop"] / (2 * n),
            updated=acc["updated"] / (3 * n),
            complete=acc["complete"] / (12 * n),
        )
        stats["balanced"] = (stats["probe"] + stats["stop"]) / 2
        if any(not isclose(result[arm][k], v) for k, v in stats.items()):
            raise ValueError("incorrect arm result")
        rates[arm] = stats
    passed = (
        counts["split"]["probe"] >= 205
        and counts["split"]["stop"] >= 410
        and rates["split"]["balanced"] - rates["joint"]["balanced"] >= 0.1 - 1e-12
    )
    if passed != result["advance"]:
        raise ValueError("wrong decision")
    return dict(
        **report,
        **counts,
        before=before,
        forced=forced,
        paired_updates=paired_updates,
        after=follow_up(c, updates),
        layout=by_layout,
        vocabulary=vocab,
        paired=paired,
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
        stops=Counter(e["reason"] for e in events),
    )
    print(json.dumps(report, indent=2, sort_keys=True))
