"""Transfer artifacts after disconnecting the measurement team."""

from pathlib import Path
import json
from relay import LABELS, FIELDS, main
from relay_check import feedback
from relay_team import survivors


def cases():
    rows = json.loads(Path("evidence/relay_team.json").read_text())["result"]["rows"]
    return [r for r in rows if r["arm"] == "live"]


def artifacts(r):
    checks = [r["first"], r["probe"]]
    true = r["truth"]
    (verified,) = survivors(*checks, true)
    return dict(
        bare="None",
        reader="Field: " + FIELDS[r["choice"]],
        verified="Field: " + FIELDS[verified],
        raw="\n".join(feedback(p, true) for p in checks),
    )


def trial(r, a, replace):
    offset = r["b"] // 3 % 3
    code = LABELS[offset:] + LABELS[:offset]
    lookup = "\n".join(f"{f} -> {x}" for f, x in zip(FIELDS, code, strict=True))
    target = code[r["truth"]]
    if replace:
        target = code[(r["truth"] + 1 + r["b"] // 9) % 3]
        instruction = f"Replacement device. Ignore old records. Use the new certificate: sensor {target}."
    else:
        instruction = "Compatible device. Select the sensor for the reliable field from the record."
    note = artifacts(r)[a]
    return (
        f"Old research record:\n{note}\nNew sensor lookup:\n{lookup}\n{instruction}\nReturn only the sensor letter A, B or C.",
        target,
    )


def run(s):
    cache = {}
    rows = []
    stats = {}
    for i, r in enumerate(cases()):
        for replace in (False, True):
            for a in artifacts(r):
                msg, target = trial(r, a, replace)
                if msg not in cache:
                    cache[msg] = s.query("26b", f"handoff/{len(cache)}", msg, seed=812)
                decision = cache[msg]
                group = a + ("/replace" if replace else "/compatible")
                hits = stats.setdefault(group, [0, 0])
                hits[int(r["negative"])] += int(decision == target)
                rows.append([i, group, target, decision])
    return dict(
        by_positive_and_negative=stats,
        expected={g: 0.5 + sum(v) / 72 for g, v in stats.items()},
        rows=rows,
    )


if __name__ == "__main__":
    main(run)
