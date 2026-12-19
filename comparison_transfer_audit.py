"""Recount transfer from the printed comparisons and the original practice log."""

import json
import sys
from collections import Counter
from itertools import product
from pathlib import Path

from binary_update_audit import KEEP, MENUS
from comparison_transfer import SOURCE, TARGETS, TRAIN
from induction import digest
from memory_action_audit import display, read
from pilot import seed_for
from update_format_audit import lines

ARMS = ("feedback", "practice", "bare")
QUESTIONS = {"match": "一致", "conflict": "矛盾"}


def check_review(reviews, old, archive):
    expected = []
    errors = 0
    for event in old.values():
        prediction, observation, question = lines(event)[:3]
        x, y = prediction.split()[1], observation.split()[1]
        kind = "一致" if "一致" in question else "矛盾"
        own = display(event)[1]
        correct = ("いいえ", "はい")[(x == y) == (kind == "一致")]
        expected.append("／".join((x, y, kind, own, correct)))
        errors += correct != own

    lookup = {e["key"]: e for e in reviews}
    keys = [f"learn45/{a}/{i}" for i in range(4) for a in ARMS[:2]]
    if len(reviews) != 8 or set(lookup) != set(keys):
        raise ValueError("incomplete review")
    notes = {a: [] for a in ARMS[:2]}
    excluded = []
    labels = [word for pair in TARGETS for word in pair]
    for i in range(4):
        feedback, practice = (lookup[f"learn45/{a}/{i}"] for a in ARMS[:2])
        msg = lines(feedback)
        hidden = [s.rsplit("／", 1)[0] + "／不明" for s in msg[2:-1]]
        if (
            sorted(msg[2:-1]) != sorted(expected)
            or any(word in "\n".join(msg) for word in labels)
            or lines(practice) != [*msg[:2], *hidden, msg[-1]]
            or feedback["body"]["options"] != practice["body"]["options"]
        ):
            raise ValueError("unmatched practice")
        for arm, event in zip(ARMS, (feedback, practice)):
            note = " ".join(event["response"].split())
            if (
                event["reason"] != "stop"
                or not 1 <= len(note) <= 100
                or any(word in note for word in (*TRAIN, *labels))
            ):
                excluded.append(event["key"])
                note = ""
            notes[arm].append(note)
    if archive != dict(notes=notes, sha256=digest(notes)):
        raise ValueError("changed memory")
    bank = list(dict.fromkeys(["", *notes["feedback"], *notes["practice"]]))
    notes["bare"] = [""] * 4
    return (
        bank,
        {k: [bank.index(n) for n in ns] for k, ns in notes.items()},
        errors,
        excluded,
    )


def decode(events, old, bank):
    lookup = {e["key"]: e for e in events}
    if len(lookup) != len(events) or len(events) != 160 * len(bank):
        raise ValueError("duplicate or incomplete choices")
    hits = {}
    repeated = invalid = 0
    for j, note in enumerate(bank):
        prefix = ["引継ぎメモ " + note] if note else []
        for v, words in enumerate((*TARGETS, TRAIN)):
            seed = (
                seed_for("single44", 0) if words == TRAIN else seed_for("transfer45", v)
            )
            for x, y, kind, r in product(range(2), range(2), KEEP, range(4)):
                key = f"{x}{y}/{kind}/{r}"
                event = lookup.get(f"transfer45/{j}/{v}/{key}")
                expected = [
                    *prefix,
                    "予測 " + words[x],
                    "観察結果 " + words[y],
                    f"予測は観察結果と{QUESTIONS[kind]}しますか。記号だけで回答。",
                    *MENUS[r],
                ]
                ref = old["single44/single/0" + key]
                options = ref["body"]["options"] | {"seed": seed}
                if (
                    event is None
                    or lines(event) != expected
                    or len(event["body"]["messages"]) != 1
                    or event["body"]["options"] != options
                ):
                    raise ValueError("changed comparison or settings")
                answer = display(event)[1]
                if not note and words == TRAIN:
                    if event["body"] != ref["body"]:
                        raise ValueError("changed source retest")
                    repeated += answer == display(ref)[1]
                invalid += answer is None
                hits[j, v, r, x, y, kind] = answer is not None and (
                    answer == KEEP[kind]
                ) == (x == y)
    return hits, repeated, invalid


def layout(hits, j, v, r):
    # A redundant observation always matches both candidates. A decisive
    # first observation must also reject the other prediction in both wordings.
    cells = {
        (x, y): [hits[j, v, r, x, y, k] for k in KEEP]
        for x, y in product(range(2), repeat=2)
    }
    correct = sum(map(sum, cells.values()))
    complete = int(correct == 8)
    preserve = ambiguous = 0
    for a, b in product(range(2), repeat=2):
        if all(cells[a, a]) and all(cells[b, b]):
            ambiguous += 2
            if all(cells[1 - a, a]):
                preserve += 4
    return Counter(
        correct=correct,
        complete=complete,
        pairs=8 * complete,
        preserve=preserve,
        ambiguous=ambiguous,
    )


def audit(reviews, events, archive, result):
    old = {e["key"]: e for e in read(SOURCE) if "/single/0" in e["key"]}
    bank, index, errors, excluded = check_review(reviews, old, archive)
    if result["index"] != index or result["prior"] != archive["sha256"]:
        raise ValueError("wrong note assignment")
    hits, repeated, invalid = decode(events, old, bank)
    by_order = {}
    by_vocab = {}
    wins = {}
    for arm, ids in index.items():
        targets, source = Counter(), Counter()
        passes = set()
        vocab = [0] * 4
        correct = [0] * 4
        for i, j in enumerate(ids):
            for r in range(4):
                source.update(layout(hits, j, 4, r))
                for v in range(4):
                    counts = layout(hits, j, v, r)
                    targets.update(counts)
                    correct[v] += counts["correct"]
                    if counts["complete"]:
                        passes.add((i, v, r))
                        vocab[v] += 1
        if (
            result[arm] != targets
            or result["source"][arm] != source
            or result["vocabulary"][arm] != vocab
        ):
            raise ValueError("incorrect transfer counts")
        wins[arm] = passes
        by_order[arm] = [sum(i == order for i, _, _ in passes) for order in range(4)]
        by_vocab[arm] = correct
    feedback = wins["feedback"]
    advance = len(feedback) >= 52
    for arm in ARMS[1:]:
        gains = len(feedback - wins[arm])
        losses = len(wins[arm] - feedback)
        if result["paired"][arm] != dict(gains=gains, losses=losses):
            raise ValueError("wrong paired comparison")
        advance &= gains - losses >= 7
    if advance != result["advance"]:
        raise ValueError("wrong decision")
    return dict(
        review_errors=errors,
        excluded=excluded,
        bare_repeated=repeated,
        invalid=invalid,
        by_order=by_order,
        correct_by_vocabulary=by_vocab,
    )


def usage(events):
    return dict(
        calls=len(events),
        reasons=Counter(e["reason"] for e in events),
        input_tokens=sum(e["input_tokens"] for e in events),
        output_tokens=sum(e["output_tokens"] for e in events),
        max_context=max(e["input_tokens"] + e["output_tokens"] for e in events),
    )


def main():
    root = Path(sys.argv[1])
    reviews, events = [read(root / (s + ".jsonl")) for s in ("learn", "transfer")]
    archive, result = [
        json.loads((root / (s + ".json")).read_text()) for s in ("learn", "transfer")
    ]
    report = audit(reviews, events, archive, result)
    report.update(learn=usage(reviews), transfer=usage(events))
    print(json.dumps(report, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
