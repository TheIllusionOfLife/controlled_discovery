"""Learn a shortlist, actively test it, and transfer a frozen Boolean rule."""

from itertools import permutations, product
from random import Random
from statistics import mean

from composition import PROGRAMS
from discovery import compare
from pilot import seed_for
from specialties import FIELDS, RULES, oracle, order, predictions, pure

BLOCKS = range(26016, 26040)
ARMS = ("exchange", "private", "shuffled")
OPS = "&|^"
FULL = tuple(p for p in PROGRAMS if len(p) == 2 or p[:2] < p[3:])


def panel(block, test):
    parity = seed_for("joint-parity", block) % 2
    rows = [r for r in product((0, 1), repeat=4) if (sum(r) % 2 != parity) == test]
    Random(f"panel/{block}/{test}").shuffle(rows)
    return rows


def outcomes(block, rows, op):
    switch, clock, *_ = order(block)
    acceptable = {"&": {(1, 1)}, "|": {(1, 0), (0, 1), (1, 1)}, "^": {(1, 0), (0, 1)}}[
        op
    ]
    return [
        int((r[ord(switch) - 65], 1 - r[ord(clock) - 65]) in acceptable) for r in rows
    ]


def predict(program, row):
    def bit(test):
        if test not in RULES:
            raise ValueError("invalid sensor")
        return int(row[ord(test[0]) - 65] == int(test[1] == "+"))

    x = bit(program[:2])
    if len(program) == 2:
        return x
    if len(program) != 5 or program[2] not in OPS:
        raise ValueError("invalid circuit")
    y = bit(program[3:])
    return {"&": x & y, "|": x | y, "^": x ^ y}[program[2]]


def matrix(forms, rows):
    return [[predict(form, r) for r in rows] for form in forms]


def catalog(x, y):
    return [x, y, *(x + op + y for op in OPS)]


def best(grid, observed):
    errors = [sum(row[i] != v for i, v in observed.items()) for row in grid]
    low = min(errors)
    return [k for k, e in enumerate(errors) if e == low], low


def question(grid, observed):
    eligible, errors = best(grid, observed)
    lines = [
        "Choose one unused experiment to distinguish the leading hypotheses. "
        "Each row lists the predicted binary answers for hypotheses 1,2,3 in that order. "
        "Prefer a row where the leading hypotheses disagree. Return the row letter.",
        f"Leading hypotheses: {[i + 1 for i in eligible]}. Errors each: {errors}.",
    ]
    available = []
    for i, bits in enumerate(zip(*grid, strict=True)):
        label = chr(65 + i)
        if i not in observed:
            available.append(label)
        lines.append(
            label
            + " "
            + " ".join(map(str, bits))
            + (f" observed={observed[i]}" if i in observed else "")
        )
    return "\n".join(lines), available


def inquire(grid, truth, ask):
    observed = {}
    steps = []
    for step in range(2):
        prompt, options = question(grid, observed)
        choice = ask(step, prompt, options)
        if choice not in options:
            raise ValueError("repeated or invalid query")
        i = ord(choice) - 65
        observed[i] = truth[i]
        leaders, errors = best(grid, observed)
        steps.append(dict(answer=truth[i], leaders=leaders, errors=errors))
    return dict(queries=list(observed), steps=steps, winner=leaders[0])


def random_score(grid, truth, scores):
    return mean(
        scores[best(grid, {i: truth[i], j: truth[j]})[0][0]]
        for i, j in permutations(range(len(truth)), 2)
    )


def greedy_score(grid, truth, scores):
    observed = {}
    for _ in range(2):
        eligible, _ = best(grid, observed)

        def cost(i):
            ones = sum(grid[k][i] for k in eligible)
            return ones**2 + (len(eligible) - ones) ** 2

        pick = min((i for i in range(len(truth)) if i not in observed), key=cost)
        observed[pick] = truth[pick]
    return mean(scores[k] for k in best(grid, observed)[0])


def propose(forms):
    return (
        "Two learned tests are available for a new device. A plus sign means a changed "
        "sensor, a minus sign means unchanged. A response can depend on the tests alone "
        "or in combination. & means both, | means at least one, ^ means exactly one. "
        "Propose three distinct plausible hypotheses for testing, most plausible first. "
        "Return three option letters without spaces.\n"
        + "\n".join(f"{label} {form}" for label, form in forms.items())
    )


def learn(log, b):
    cache = {}

    def call(key, stage, msg, options):
        seed = seed_for("active-lab", b, stage)
        signature = seed, msg, tuple(options)
        if signature not in cache:
            name = f"{b}/{key}"
            cache[signature] = (name, log.ask(name, seed, msg, programs=options))
        return cache[signature]

    rng = Random(f"training/{b}")
    opts = rng.sample(RULES, len(RULES))
    first = call(
        "first",
        "first",
        predictions(pure(b, "first", 4, FIELDS[0]), "trained", None, opts),
        opts,
    )
    opts = rng.sample(RULES, len(RULES))
    packet = pure(b, "second", 4, FIELDS[1])
    positions = rng.sample(range(5), 5)
    ids = "ABCDE"
    rankings = rng.sample(["".join(p) for p in permutations(ids, 3)], 60)
    pool = panel(b, False)
    arms = {}
    for arm in rng.sample(ARMS, len(ARMS)):
        prior = first[1] if arm == "private" else None
        msg = predictions(
            packet, "shuffled" if arm == "shuffled" else "trained", prior, opts
        )
        second = call(arm + "/second", "second", msg, opts)
        forms = catalog(first[1], second[1])
        displayed = {k: forms[i] for k, i in zip(ids, positions, strict=True)}
        proposal = call(arm + "/propose", "propose", propose(displayed), rankings)
        shortlist = [displayed[k] for k in proposal[1]]
        grid = matrix(shortlist, pool)
        laws = {}
        for op in OPS:
            keys = []

            def ask(step, prompt, options):
                key, choice = call(f"{arm}/{op}/{step}", step, prompt, options)
                keys.append(key)
                return choice

            trial = inquire(grid, outcomes(b, pool, op), ask)
            laws[op] = trial | dict(requests=keys, program=shortlist[trial["winner"]])
        arms[arm] = dict(
            second=second, proposal=proposal, shortlist=shortlist, laws=laws
        )
    return dict(first=first, arms=arms)


def evaluate(b, history):
    pool, test = panel(b, False), panel(b, True)
    exchange = history["arms"]["exchange"]
    selected = exchange["shortlist"]
    restricted = catalog(history["first"][1], exchange["second"][1])
    ideal = catalog(*oracle(b))[2:]
    results = {}
    for op in OPS:
        truth = outcomes(b, pool, op)
        expected = outcomes(b, test, op)

        def score(form):
            return mean(
                predict(form, r) == y for r, y in zip(test, expected, strict=True)
            )

        def guided(forms):
            return greedy_score(matrix(forms, pool), truth, list(map(score, forms)))

        results[op] = {
            arm: score(info["laws"][op]["program"])
            for arm, info in history["arms"].items()
        } | dict(
            initial=score(selected[0]),
            random=random_score(
                matrix(selected, pool), truth, list(map(score, selected))
            ),
            restricted=guided(restricted),
            full=guided(FULL),
            ideal=guided(ideal),
        )
    return results


def summarize(scores):
    if set(scores) != set(BLOCKS):
        raise ValueError("incomplete blocks")
    series = {
        k: {b: v[k] for b, v in scores.items()}
        for k in (*ARMS, "initial", "random", "restricted", "full", "ideal")
    }
    means = {k: mean(v.values()) for k, v in series.items()}
    effects = {
        k: compare(series["exchange"], v) for k, v in series.items() if k != "exchange"
    }

    def passes(k):
        return effects[k]["mean"] >= 0.05 and effects[k]["low"] > 0

    transfer = means["exchange"] >= 0.75 and passes("initial") and passes("shuffled")
    return dict(
        means=means,
        effects=effects,
        transfer=transfer,
        active_gain=passes("random"),
        social=transfer and passes("private"),
    )


def diagnostics(histories):
    out = {}
    for arm in ARMS:
        counts = dict(components=0, covered=0, exhausted=0, recovered=0)
        for b, h in histories.items():
            a = h["arms"][arm]
            counts["components"] += int((h["first"][1], a["second"][1]) == oracle(b))
            inputs = list(product((0, 1), repeat=4))
            for op, trial in a["laws"].items():
                truth = outcomes(b, inputs, op)
                counts["covered"] += int(truth in matrix(a["shortlist"], inputs))
                counts["exhausted"] += int(trial["steps"][-1]["errors"] > 0)
                counts["recovered"] += int(
                    truth == matrix([trial["program"]], inputs)[0]
                )
        out[arm] = counts
    return out


def study(log):
    histories = {b: learn(log, b) for b in BLOCKS}
    scores = {b: evaluate(b, h) for b, h in histories.items()}
    averaged = {
        b: {k: mean(v[k] for v in rows.values()) for k in rows["&"]}
        for b, rows in scores.items()
    }
    return dict(
        summary=summarize(averaged),
        diagnostics=diagnostics(histories),
        same_pair=sum(
            h["arms"]["exchange"]["second"][1] == h["arms"]["private"]["second"][1]
            for h in histories.values()
        ),
        histories=histories,
        scores=scores,
    )
