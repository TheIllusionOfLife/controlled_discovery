"""Independently filter the rules by their full truth sets and pair the contrasts."""

import json
import sys
from collections import Counter, defaultdict
from pathlib import Path

import hypothesis_choice as study
import induction
import simplification as prior
from simplification_audit import SETS


def check(b, d, swap):
    names = ("X", "Y") if not swap else ("Y", "X")
    coverage = dict(zip(names, (SETS[b.seed], SETS[b.broad]), strict=True))
    allowed = {}
    for x in b.probes:
        for k, inputs in coverage.items():
            allowed.setdefault(x + str(int(x in inputs)), []).append(k)
    if len(d["queries"]) != 3 or set(d["responses"]) != set(allowed):
        raise ValueError("incomplete observations")
    truth = {case: ks[0] if len(ks) == 1 else "Z" for case, ks in allowed.items()}
    singles = [case for case, k in truth.items() if k != "Z"]
    if len(singles) != 2 or {case[:-1] for case in singles} != {b.informative}:
        raise ValueError("non-unique experiment")
    chosen = []
    for r, k in enumerate(d["queries"]):
        menu = dict(zip("ABC", b.probes[r:] + b.probes[:r], strict=True))
        chosen.append(menu.get(k))
    selected = [x == b.informative for x in chosen]
    passed = {case: answer == truth[case] for case, answer in d["responses"].items()}
    both = all(passed[case] for case in singles)
    flags = dict(
        selected=selected,
        both=[both],
        joint=[v and both for v in selected],
        ambiguous=[passed[case] for case in sorted(allowed) if truth[case] == "Z"],
        decisive=[passed[case] for case in sorted(singles)],
        narrow=[passed[case] for case in singles if truth[case] == names[0]],
        broad=[passed[case] for case in singles if truth[case] == names[1]],
    )
    metrics = {k: sum(v) for k, v in flags.items()}
    metrics["invalid"] = sum(x is None for x in chosen + list(d["responses"].values()))
    return flags, metrics, truth, None not in chosen and len(set(chosen)) == 1


def previous(blocks):
    data = json.loads(
        (Path(__file__).parent / "evidence/simplification36/learn.json").read_text()
    )
    if data["sha256"] != induction.digest({k: data[k] for k in ("blocks", "prior")}):
        raise ValueError("changed prior archive")
    selected = []
    both = []
    for b, row in zip(blocks, data["blocks"], strict=True):
        probe = b.informative
        selected.extend([x == probe for x in row["choices"]] * 2)
        observed = row["observed"]
        ok = (
            observed[probe + " 失敗"] == b.seed and observed[probe + " 成功"] == b.broad
        )
        both.extend([ok, ok])
    return dict(selected=selected, both=both)


def contrast(a, b):
    out = {}
    for key, baseline in b.items():
        delta = Counter(x - y for x, y in zip(a[key], baseline, strict=True))
        out[key] = dict(gains=delta[1], losses=delta[-1])
    return out


def audit(archive, result):
    if (
        induction.digest(archive["blocks"]) != archive["sha256"]
        or result["sha256"] != archive["sha256"]
    ):
        raise ValueError("archive mismatch")
    blocks = prior.blocks()
    ref = previous(blocks)
    report = {"prior": {k: sum(v) // 2 for k, v in ref.items()}}
    all_flags = {}
    for arm in study.ARMS:
        counts = Counter()
        positions = Counter()
        hits = Counter()
        by_target = {k: Counter() for k in "XYZ"}
        stable = 0
        flags = defaultdict(list)
        for b, block, row in zip(
            blocks, archive["blocks"], result["rows"], strict=True
        ):
            for swap in range(2):
                d = block[arm][str(swap)]
                part, metrics, truth, same = check(b, d, swap)
                if metrics != row[arm][swap]:
                    raise ValueError("wrong matched row")
                counts.update(metrics)
                positions.update(d["queries"])
                hits.update(
                    k
                    for k, ok in zip(d["queries"], part["selected"], strict=True)
                    if ok
                )
                for case, target in truth.items():
                    by_target[target][d["responses"][case]] += 1
                stable += same
                for key, v in part.items():
                    flags[key].extend(v)
        counts["advance"] = (
            counts["selected"] >= 346
            and counts["both"] >= 116
            and counts["ambiguous"] >= 308
            and counts["joint"] >= 231
        )
        if dict(counts) != result["summary"][arm]:
            raise ValueError("wrong totals or decision")
        report[arm] = dict(
            positions=[positions[k] for k in "ABC"],
            hits=[hits[k] for k in "ABC"],
            by_target={k: [v[a] for a in "XYZ"] for k, v in by_target.items()},
            stable=stable,
            both_swaps=sum(all(flags["both"][j : j + 2]) for j in range(0, 192, 2)),
            all_menus=sum(all(flags["selected"][j : j + 6]) for j in range(0, 576, 6)),
            joint_uniform=counts["both"] / 576,
            assignment=[
                dict(
                    selected=sum(
                        flags["selected"][j] for j in range(576) if (j // 3) % 2 == s
                    ),
                    both=sum(flags["both"][s::2]),
                )
                for s in range(2)
            ],
        )
        all_flags[arm] = flags
        report[arm + "_vs_prior"] = contrast(flags, ref)
    report["table_vs_rules"] = contrast(all_flags["table"], all_flags["rules"])
    return report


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
        calls=len(events),
        input_tokens=sum(e["input_tokens"] for e in events),
        output_tokens=sum(e["output_tokens"] for e in events),
        max_tokens=max(e["input_tokens"] + e["output_tokens"] for e in events),
        stops=Counter(e["reason"] for e in events),
    )
    print(json.dumps(report, indent=2, sort_keys=True))
