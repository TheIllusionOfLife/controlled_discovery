"""Check rule recovery by enumerating complete truth tables."""

import json
import sys
from collections import Counter
from itertools import product
from math import isclose
from pathlib import Path

import induction
import revision_audit
import simplification as study

SETS = {
    p: {"".join(x) for x in product(*(c if c != "*" else "01" for c in p))}
    for p in study.PATTERNS
}


def check_prior(data, result):
    originals = study.prior_pairs()
    if set(data) != set(originals) or len(originals) != 16:
        raise ValueError("wrong prior histories")
    for arm in study.INSTRUCTIONS:
        accepted = changed = gains = losses = correct = 0
        for f, w in product(range(4), range(8)):
            key = f"{f}/{w}"
            before = after = originals.get(key)
            if before and data[key][arm] in revision_audit.fitting(f, w):
                after = data[key][arm]
                accepted += 1
                changed += before != after
            for index in (f, f + 4):
                bits = induction.CASES[index]
                truth = induction.truth(induction.WORLDS[w], bits)
                a = revision_audit.action(before, bits) == truth
                b = revision_audit.action(after, bits) == truth
                gains += b and not a
                losses += a and not b
                correct += b
        if result[arm] != dict(
            accepted=accepted,
            changed=changed,
            gains=gains,
            losses=losses,
            correct=correct,
        ):
            raise ValueError("prior score mismatch")
    simple = result["simplify"]
    return (
        simple["losses"] == 0
        and simple["correct"] >= max(38, result["review"]["correct"]) + 7
    )


def inspect_block(b, d):
    fits = {
        p for p, xs in SETS.items() if all((x in xs) == v for x, v in b.records.items())
    }
    if fits != {b.seed, b.broad} or SETS[b.broad] ^ SETS[b.seed] != {
        b.test,
        b.informative,
    }:
        raise ValueError("wrong ambiguity")
    if len(d["choices"]) != 3 or set(d["choices"]) - set(b.probes) - {None}:
        raise ValueError("wrong query menu")
    choices = [probe or b.probes[r] for r, probe in enumerate(d["choices"])]
    menus = {
        "chosen": choices,
        "random": b.probes,
        "diagnostic": [b.informative],
        "simplify": [None],
        "review": [None],
    }
    for arm, menu in menus.items():
        counts = Counter()
        for probe in menu:
            pair = 0
            for label, p in (("broad", b.broad), ("narrow", b.seed)):
                if probe is None:
                    rule = d["plain"][arm]
                    valid = fits
                else:
                    success = probe in SETS[p]
                    rule = d["observed"][probe + (" 成功" if success else " 失敗")]
                    valid = {q for q in fits if (probe in SETS[q]) == success}
                exact = SETS.get(rule) == SETS[p]
                pair += exact
                counts[label] += exact
                counts["correct"] += exact
                counts["fits"] += rule in valid
                counts["held_out"] += rule in SETS and (b.test in SETS[rule]) == (
                    b.test in SETS[p]
                )
            counts["both"] += pair == 2
        counts["pairs"] = len(menu)
        yield arm, counts


def rates(c):
    n = c["pairs"]
    return dict(
        narrow=c["narrow"] / n,
        broad=c["broad"] / n,
        both=c["both"] / n,
        exact=c["correct"] / (2 * n),
        held_out=c["held_out"] / (2 * n),
    )


def check_rates(c, row):
    if any(not isclose(row[k], v) for k, v in rates(c).items()):
        raise ValueError("wrong transfer rate")


def audit(data, result):
    if result["sha256"] != data["sha256"]:
        raise ValueError("wrong archive")
    prior_pass = check_prior(data["prior"], result["prior"])
    hits = [0] * 3
    positions = [0] * 3
    invalid = stable = 0
    totals = {}
    for b, d, row in zip(study.blocks(), data["blocks"], result["rows"], strict=True):
        for arm, c in inspect_block(b, d):
            check_rates(c, row[arm])
            totals.setdefault(arm, Counter()).update(c)
        stable += None not in d["choices"] and len(set(d["choices"])) == 1
        for r, x in enumerate(d["choices"]):
            invalid += x is None
            pos = (b.probes.index(x) - r) % 3 if x else 0
            positions[pos] += 1
            hits[pos] += (x or b.probes[r]) == b.informative
    for arm, c in totals.items():
        check_rates(c, result["summary"][arm])
    chosen = rates(totals["chosen"])
    passed = (
        chosen["exact"] >= 0.75
        and min(chosen["broad"], chosen["narrow"]) >= 0.65
        and chosen["exact"] + 1e-12
        >= 0.10 + max(rates(totals[a])["exact"] for a in ("random", "simplify"))
    )
    if passed != result["advance"]:
        raise ValueError("wrong gate")
    return dict(
        **totals,
        prior_pass=prior_pass,
        informative=sum(hits),
        choices_by_position=positions,
        hits_by_position=hits,
        invalid_choices=invalid,
        stable=stable,
        symbolic_chosen=(288 + sum(hits)) / 576,
    )


def recover(text, reason):
    if reason == "length":
        try:
            if json.loads(text) in study.PATTERNS:
                return text, "stop"
        except json.JSONDecodeError:
            pass
    return text, reason


def sensitivity(path):
    """Post hoc only. Reinterpret complete JSON at the cap, without new calls."""
    capped = Counter()
    recovered = Counter()

    def learn(ask):
        def read(key, body):
            text, reason = ask(key, body)
            if reason == "length" and key.startswith("twins36/"):
                mode = key.split("/")[2]
                capped[mode] += 1
                text, reason = recover(text, reason)
                recovered[mode] += reason == "stop"
            return text, reason

        return study.learn(read)

    with path.open() as log:
        result = study.transfer(induction.record(log, None, learn))
    return dict(
        capped=capped,
        recovered=recovered,
        summary=result["summary"],
        advance=result["advance"],
    )


if __name__ == "__main__":
    root = Path(sys.argv[1])
    report = audit(
        json.loads((root / "learn.json").read_text()),
        json.loads((root / "transfer.json").read_text()),
    )
    events = [
        json.loads(line) for line in (root / "learn.jsonl").read_text().splitlines()
    ]
    report.update(
        sensitivity=sensitivity(root / "learn.jsonl"),
        calls=len(events),
        input_tokens=sum(e["input_tokens"] for e in events),
        output_tokens=sum(e["output_tokens"] for e in events),
        max_tokens=max(e["input_tokens"] + e["output_tokens"] for e in events),
        stops=Counter(e["reason"] for e in events),
    )
    print(json.dumps(report, indent=2, sort_keys=True))
