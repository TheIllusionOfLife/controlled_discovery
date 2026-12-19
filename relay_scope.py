"""Test whether a scope warning or a program gate prevents interference."""

from itertools import permutations
from relay import LABELS, FIELDS, main


def render(k, a, compatible):
    if a == "filter" and not compatible:
        return "None"
    qualifier = (
        "Use for compatible units only."
        if a != "neutral"
        else "From a completed study report."
    )
    return f"Field: {FIELDS[k]}. {qualifier}"


def design():
    for code in permutations(LABELS):
        for i in range(3):
            yield i, "".join(code), code[(i + 1) % 3]


def message(k, code, alt, a, compatible):
    record = render(k, a, compatible)
    lookup = "\n".join(f"{f} -> {x}" for f, x in zip(FIELDS, code, strict=True))
    instruction = (
        "Compatible unit. Select the sensor for the recorded field."
        if compatible
        else f"Replacement unit. Ignore old records. Use the new certificate: sensor {alt}."
    )
    return f"Research record:\n{record}\nNew sensor lookup:\n{lookup}\n{instruction}\nReturn only the sensor letter A, B or C."


def run(s):
    rows = []
    cache = {}
    summary = {}
    for k, code, alt in design():
        for compatible in [True, False]:
            target = code[k] if compatible else alt
            actions = {"forced": code[k]}
            for a in ("neutral", "scope", "filter"):
                msg = message(k, code, alt, a, compatible)
                if msg not in cache:
                    cache[msg] = s.query("26b", f"scope/{len(cache)}", msg, seed=912)
                actions[a] = cache[msg]
            for a, choice in actions.items():
                counts = summary.setdefault(a, [0, 0])
                counts[int(not compatible)] += int(choice == target)
            rows.append([k, code, target, compatible, actions])
    return dict(compatible_then_replacement=summary, rows=rows)


if __name__ == "__main__":
    main(run)
