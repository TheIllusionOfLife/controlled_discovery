"""Independent lab methods learned from identical tables with different feedback."""

from dataclasses import dataclass
from itertools import permutations
from random import Random
from statistics import mean

from discovery import compare
from pilot import seed_for

BLOCKS = range(25008, 25032)
FRESH = range(25032, 25056)
FIELDS = ("intervention", "recurrence")
RULES = tuple(x + op for x in "ABCD" for op in "+-")
STAGES = ("first", "second", "evaluation")


@dataclass(frozen=True)
class Device:
    active: bool
    period: int
    bit: int

    def output(self, switch, time):
        return self.bit ^ int(switch and self.active and time % self.period == 0)

    def clock(self, time):
        return (self.bit + time // (self.period // 2)) % 2


@dataclass(frozen=True)
class Task:
    # Each sensor records a paired reading for each of the four devices.
    readings: tuple
    answer: int


def order(block):
    return tuple(permutations("ABCD"))[block % 24]


def oracle(block):
    a, b, _, _ = order(block)
    return a + "+", b + "-"


def apparatus(block, sets, field, rng):
    active, recurring, _, _ = sets
    devices = [
        Device(
            field == "recurrence" or i in active,
            2 if field == "intervention" or i in recurring else 4,
            rng.randrange(2),
        )
        for i in range(4)
    ]
    answers = [i for i, d in enumerate(devices) if d.output(0, 2) != d.output(1, 2)]
    if len(answers) != 1:
        raise ValueError("ambiguous lab")
    # Uninstrumented contrasts are replaced by matched nuisance readings.
    columns = [None] * 4
    for j, (letter, subset) in enumerate(zip(order(block), sets, strict=True)):
        bits = []
        for i, d in enumerate(devices):
            if j == 0 and field != "recurrence":
                change = d.output(0, 0) != d.output(1, 0)
            elif j == 1 and field != "intervention":
                change = d.clock(0) != d.clock(2)
            else:
                change = (i in subset) ^ (j % 2 == 1)
            bits.append(int(change))
        columns[ord(letter) - 65] = tuple(bits)
    return Task(tuple(columns), answers[0])


def pure(block, stage, n, field):
    if (
        field not in FIELDS
        or stage not in STAGES
        or n != dict(first=4, second=4, evaluation=32)[stage]
    ):
        raise ValueError("invalid pure panel")
    seen = set()
    for name in STAGES:
        rng = Random(f"single/{block}/{name}")
        result = []
        while len(result) < (n if name == stage else 4):
            columns = [rng.sample(range(4), 4) for _ in range(4)]
            batch = [
                apparatus(block, [{i} for i in indices], field, rng)
                for indices in zip(*columns)
            ]
            if not any(m.readings in seen for m in batch):
                result.extend(batch)
                seen.update(m.readings for m in batch)
        if name == stage:
            return result


def mixed(block, stage, n):
    if n != 24:
        raise ValueError("expected a complete cycle")
    rng = Random(f"interaction/{block}/{stage}")
    result = []
    for a, b, c, _ in rng.sample(list(permutations(range(4))), 24):
        noise = [set(rng.sample(range(4), 2)) for _ in range(2)]
        result.append(apparatus(block, [{a, b}, {a, c}, *noise], "mixed", rng))
    return result


def matches(readings, rule):
    if rule not in RULES:
        raise ValueError("unknown sensor test")
    bits = readings[ord(rule[0]) - 65]
    return {i for i, x in enumerate(bits) if x == int(rule[1] == "+")}


def score(tasks, rule):
    return mean(min(matches(m.readings, rule)) == m.answer for m in tasks)


def table(m):
    return " ".join(
        f"{name}+{''.join(str(i + 1) for i, x in enumerate(bits) if x)} -{''.join(str(i + 1) for i, x in enumerate(bits) if not x)}"
        for name, bits in zip("ABCD", m.readings, strict=True)
    )


def message(tasks, condition, prior=None):
    lines = [
        "Learn one reusable test to identify the responding device among 1,2,3,4 in each new lab. A to D are sensors. + lists devices whose reading changed, - lists those whose reading stayed equal. A rule like B- selects the devices after the minus sign of B. A tie picks the lowest number. Find the rule matching the most verified answers. Return one sensor letter followed by + or -."
    ]
    if prior is not None:
        lines.append(f"Previous rule {prior}. Keep or revise it using the new labs.")
    for i, m in enumerate(tasks):
        label = (
            tasks[(i + 1) % len(tasks)].answer if condition == "shuffled" else m.answer
        )
        lines.append(
            table(m) + ("" if condition == "blind" else f" answer={label + 1}")
        )
    return "\n".join(lines)


def learn(log, block, interface=None):
    records = {f: {} for f in FIELDS}
    for stage in STAGES[:2]:
        rng = Random(f"lab-order/{block}/{stage}")
        options = rng.sample(RULES, len(RULES))
        seed = seed_for("labs", block, stage)
        jobs = [(f, a) for f in FIELDS for a in ("trained", "shuffled")]
        if stage == "first":
            jobs.append((FIELDS[0], "blind"))
        rng.shuffle(jobs)
        for f, a in jobs:
            prior = records[f].get(a, {}).get("first")
            tasks = pure(block, stage, 4, f)
            request = (
                predictions(tasks, a, prior, options)
                if interface == "table"
                else message(tasks, a, prior)
            )
            prefix = f"{interface}/" if interface else ""
            rule = log.ask(
                f"{prefix}{block}/{stage}/{f}/{a}", seed, request, programs=options
            )
            if a == "blind":
                for group in FIELDS:
                    records[group]["blind"] = rule
            else:
                records[f].setdefault(a, {})[stage] = rule
    return records


def summarize(scores, blocks=BLOCKS):
    if set(scores) != set(blocks):
        raise ValueError("missing blocks")
    summary = {}
    for f in FIELDS:
        series = {
            a: {b: pair[f][a] for b, pair in scores.items()}
            for a in scores[blocks[0]][f]
        }
        effects = {
            a: compare(series["own"], series[a]) for a in ("cross", "blind", "shuffled")
        }
        summary[f] = dict(
            means={a: mean(values.values()) for a, values in series.items()},
            effects=effects,
        )
    passed = all(
        v["means"]["own"] >= 0.70
        and all(d["mean"] >= 0.10 and d["low"] > 0 for d in v["effects"].values())
        for v in summary.values()
    )
    return dict(fields=summary, passed=passed)


def evaluate(histories):
    scores = {}
    for b, pair in histories.items():
        scores[b] = {}
        for f, other in zip(FIELDS, reversed(FIELDS), strict=True):
            tasks = pure(b, "evaluation", 32, f)
            q = pair[f]
            rules = dict(
                own=q["trained"]["second"],
                cross=pair[other]["trained"]["second"],
                blind=q["blind"],
                shuffled=q["shuffled"]["second"],
                first=q["trained"]["first"],
            )
            scores[b][f] = {a: score(tasks, w) for a, w in rules.items()}
    return scores


def study(log):
    histories = {b: learn(log, b) for b in BLOCKS}
    scores = evaluate(histories)
    return dict(summary=summarize(scores), histories=histories, scores=scores)


def predictions(tasks, condition, prior, options):
    lines = [
        "Select the reusable rule whose predicted sequence matches the observed sequence in the most positions. Each digit is the responding device in a separate lab. The signs are part of the rule names. Return the rule name only."
    ]
    if prior is not None:
        lines.append(f"Previous rule {prior}. Keep or revise it using these labs.")
    for rule in options:
        digits = "".join(str(min(matches(t.readings, rule)) + 1) for t in tasks)
        lines.append(f"{rule} predicts {digits}")
    text = "\n".join(lines) + "\n"
    if condition == "blind":
        return text
    labels = tasks[1:] + tasks[:1] if condition == "shuffled" else tasks
    return text + "Observed sequence " + "".join(str(t.answer + 1) for t in labels)


def decision(raw, table, both):
    control = summarize(raw, FRESH)
    assisted = summarize(table, FRESH)
    effects = {}
    for f in FIELDS:
        effects[f] = compare(
            {b: r[f]["own"] for b, r in table.items()},
            {b: r[f]["own"] for b, r in raw.items()},
        )
    return dict(
        raw=control,
        table=assisted,
        paired=effects,
        both=both,
        passed=assisted["passed"]
        and both >= 12
        and all(v["mean"] >= 0.10 and v["low"] > 0 for v in effects.values()),
    )


def readout(log):
    histories = {"raw": {}, "table": {}}
    for b in FRESH:
        for interface in Random(f"interface/{b}").sample(list(histories), 2):
            histories[interface][b] = learn(log, b, interface)
    scores = {k: evaluate(h) for k, h in histories.items()}
    both = sum(
        tuple(h[f]["trained"]["second"] for f in FIELDS) == oracle(b)
        for b, h in histories["table"].items()
    )
    return dict(
        summary=decision(scores["raw"], scores["table"], both),
        histories=histories,
        scores=scores,
    )
