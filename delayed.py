"""Adaptive measurements with reversible evidence and method-only transfer."""

from itertools import permutations, product
from random import Random
from statistics import mean

import active
from active import OPS, matrix, outcomes, panel
from discovery import compare
from pilot import seed_for
from specialties import FIELDS, RULES, predictions, pure

PAIRS = {b: 26112 + 26159 - b for b in range(26136, 26160)}
METHODS = {
    "A": "Balance the total probability on each side of the split.",
    "B": "Balance the counts of surviving hypotheses on each side.",
    "C": "Separate the two highest probability hypotheses.",
    "D": "Balance counts across all original hypotheses, even rejected ones.",
}


def weights(grid, obs, hard=False):
    mass = [1] * len(grid)
    used = set()
    for i, v in obs:
        if i in used or not 0 <= i < len(grid[0]) or v not in (0, 1):
            raise ValueError("invalid observation")
        used.add(i)
        hit = [row[i] == v for row in grid]
        if hard:
            remaining = [w * ok for w, ok in zip(mass, hit, strict=True)]
            if any(remaining):
                mass = remaining
        else:
            mass = [w * (9 if ok else 1) for w, ok in zip(mass, hit, strict=True)]
            if all(mass):
                scale = min(mass)
                mass = [w // scale for w in mass]
            high = max(mass)
            mass = [w if 81 * w > high else 0 for w in mass]
    return mass


def build(grid, choose, hard=False, depth=3):
    tree = {}

    def visit(prefix, obs):
        mass = weights(grid, obs, hard)
        i = choose(grid, obs, mass)
        if not 0 <= i < len(grid[0]) or i in dict(obs):
            raise ValueError("invalid measurement")
        tree[prefix] = dict(query=i, observed=obs, mass=mass)
        if len(prefix) + 1 < depth:
            for v in (0, 1):
                visit(prefix + str(v), obs + [(i, v)])

    visit("", [])
    return tree


def leaves(tree, grid, hard=False, depth=3, previous=False):
    for bits in product((0, 1), repeat=depth):
        obs = []
        prefix = ""
        for v in bits:
            obs.append((tree[prefix]["query"], v))
            prefix += str(v)
        if previous:
            winners, _ = active.best(grid, dict(obs))
            mass = [int(i in winners) for i in range(len(grid))]
        else:
            mass = weights(grid, obs, hard)
        yield dict(observed=obs, mass=mass, winner=mass.index(max(mass)))


def evaluate(paths, truth, scores, clean=False):
    total = 0
    for path in paths:
        errors = sum(truth[i] != v for i, v in path["observed"])
        if clean:
            if not errors:
                return scores[path["winner"]]
        else:
            n = len(path["observed"])
            total += 9 ** (n - errors) * scores[path["winner"]]
    if clean:
        raise ValueError("missing clean path")
    return total / 10**n


def expect(tree, grid, truth, scores, hard=False, clean=False):
    return evaluate(leaves(tree, grid, hard), truth, scores, clean)


def random_paths(grid):
    for picks in permutations(range(len(grid[0])), 3):
        tree = build(grid, lambda g, o, m: picks[len(o)])
        yield list(leaves(tree, grid))


def random_score(grid, truth, scores):
    return mean(evaluate(paths, truth, scores) for paths in random_paths(grid))


def acquire(log, b):
    rng = Random(f"training/{b}")

    def ask(stage, msg, options):
        return log.ask(
            f"{b}/{stage}", seed_for("active-lab", b, stage), msg, programs=options
        )

    tests = []
    for stage, field in zip(("first", "second"), FIELDS, strict=True):
        opts = rng.sample(RULES, len(RULES))
        msg = predictions(pure(b, stage, 4, field), "trained", None, opts)
        tests.append(ask(stage, msg, opts))
    forms = active.catalog(*tests)
    ids = "ABCDE"
    shown = {k: forms[i] for k, i in zip(ids, rng.sample(range(5), 5), strict=True)}
    rankings = rng.sample(["".join(p) for p in permutations(ids, 3)], 60)
    rank = ask("propose", active.propose(shown), rankings)
    return [shown[k] for k in rank] + [shown[k] for k in ids if k not in rank]


def question(grid, obs, mass):
    lines = [
        "Choose one unused experiment to distinguish the hypotheses. Each row lists "
        "their predicted binary answers in order. Prefer disagreement between probable "
        "hypotheses. Measurements flip independently 10% of the time. Return the row letter.",
        f"Current relative weights in column order: {mass}.",
    ]
    used = dict(obs)
    opts = []
    for i, bits in enumerate(zip(*grid, strict=True)):
        label = chr(65 + i)
        if i not in used:
            opts.append(label)
        lines.append(
            label
            + " "
            + " ".join(map(str, bits))
            + (f" observed={used[i]}" if i in used else "")
        )
    return "\n".join(lines), opts


def train(log, b):
    forms = acquire(log, b)
    grid = matrix(forms, panel(b, False))
    trees = {}
    cache = {}
    for arm in ("five", "three", "hard", "previous"):
        requests = {}

        def choose(g, obs, mass):
            msg, opts = (
                active.question(g, dict(obs))
                if arm == "previous"
                else question(g, obs, mass)
            )
            seed = seed_for("active-lab", b, len(obs))
            sig = seed, msg, tuple(opts)
            prefix = "".join(str(v) for _, v in obs)
            if sig not in cache:
                key = f"{b}/{arm}/{prefix or 'start'}"
                cache[sig] = key, log.ask(key, seed, msg, programs=opts)
            requests[prefix], choice = cache[sig]
            return ord(choice) - 65

        g = grid[:3] if arm in ("three", "previous") else grid
        tree = build(g, choose, hard=arm == "hard", depth=2 if arm == "previous" else 3)
        for prefix, node in tree.items():
            node["request"] = requests[prefix]
            if arm == "previous":
                node.pop("mass")
        trees[arm] = tree
    return dict(forms=forms, trees=trees)


def policy(method):
    def choose(grid, obs, mass):
        if method == "A":
            votes = mass
        elif method == "B":
            votes = [int(w > 0) for w in mass]
        elif method == "C":
            top = sorted(range(len(mass)), key=mass.__getitem__, reverse=True)[:2]
            votes = [int(i in top and w > 0) for i, w in enumerate(mass)]
        elif method == "D":
            votes = [1] * len(mass)
        else:
            raise ValueError(method)

        def cost(i):
            return abs(
                sum(w * (2 * r[i] - 1) for r, w in zip(grid, votes, strict=True))
            )

        return min((i for i in range(len(grid[0])) if i not in dict(obs)), key=cost)

    return choose


def transfer(log, b, scores):
    opts = Random(f"methods/{b}").sample(list(METHODS), len(METHODS))
    choices = {}
    for arm in ("memory", "rotated", "blind"):
        lines = [
            "Pick a measurement method for a new device with different wiring. "
            "Five hypotheses start equally likely. Three binary measurements each have "
            "an independent 10% flip risk. Update probabilities after each measurement. "
            "Reject hypotheses trailing the leader by a factor of 81 or more. "
            "Predict with the most probable survivor. Maximize expected accuracy. "
            "Return one letter."
        ]
        for i, k in enumerate(opts):
            label = opts[(i + 1) % len(opts)] if arm == "rotated" else k
            feedback = (
                ""
                if arm == "blind"
                else f" Previous device accuracy {scores[label]:.6f}."
            )
            lines.append(f"{k} {METHODS[k]}{feedback}")
        choices[arm] = log.ask(
            f"{b}/{arm}", seed_for("method", b), "\n".join(lines), programs=opts
        )
    return choices


def score(b, record, source=False):
    forms = record["forms"]
    pool, held = panel(b, False), panel(b, True)
    grid = matrix(forms, pool)
    tests = matrix(forms, held)
    trees = record.setdefault("trees", {})
    for method in METHODS:
        trees[method] = build(grid, policy(method))
    terminals = {}
    for name, tree in trees.items():
        g = grid[:3] if name in ("three", "previous") else grid
        terminals[name] = list(
            leaves(
                tree,
                g,
                hard=name == "hard",
                depth=2 if name == "previous" else 3,
                previous=name == "previous",
            )
        )
    if not source:
        terminals["two"] = list(leaves(trees["five"], grid, depth=2))
        random = list(random_paths(grid))
    record["terminals"] = terminals
    record["laws"] = {}
    for op in OPS:
        truth = outcomes(b, pool, op)
        target = outcomes(b, held, op)
        scores = [
            mean(int(x == y) for x, y in zip(row, target, strict=True)) for row in tests
        ]
        law = dict(candidate_scores=scores)
        for mode in ("noisy", "clean"):
            clean = mode == "clean"
            values = {
                k: evaluate(paths, truth, scores, clean)
                for k, paths in terminals.items()
            }
            if not source:
                values["random"] = mean(
                    evaluate(paths, truth, scores, clean) for paths in random
                )
                values["uniform"] = mean(values[k] for k in METHODS)
                for arm, method in record["choices"].items():
                    values[arm] = values[method]
            law[mode] = values
        record["laws"][op] = law
    for mode in ("noisy", "clean"):
        record[mode] = {
            k: mean(law[mode][k] for law in record["laws"].values())
            for k in record["laws"][OPS[0]][mode]
        }


def summarize(data):
    if data.keys() != PAIRS.keys():
        raise ValueError("incomplete target panel")
    keys = next(iter(data.values())).keys()
    # All block means lie on this lattice (the 4-method denominator
    # divides 336). Restore exact ties before counting signs.
    scale = len(OPS) * 8 * 10**3 * 336
    arms = {k: {b: round(v[k] * scale) / scale for b, v in data.items()} for k in keys}
    result = dict(
        means={k: mean(vals.values()) for k, vals in arms.items()}, contrasts={}
    )
    for gate, arm, refs in (
        ("retention", "five", ["three"]),
        ("delay", "five", ["hard"]),
        ("active", "five", ["random"]),
        ("carry", "memory", ["blind", "rotated", "uniform"]),
    ):
        passed = True
        for ref in refs:
            diff = compare(arms[arm], arms[ref])
            result["contrasts"][f"{arm}-{ref}"] = diff
            passed &= diff["mean"] >= 0.02 and diff["low"] > 0
        result[gate] = passed
    return result


def study(log):
    sources = {}
    targets = {}
    for b, s in PAIRS.items():
        src = dict(forms=acquire(log, s))
        score(s, src, source=True)
        sources[s] = src
        choices = transfer(log, b, src["noisy"])
        targets[b] = dict(source=s, choices=choices, **train(log, b))
    for b, record in targets.items():
        score(b, record)
    return dict(
        sources=sources,
        targets=targets,
        **{
            mode: summarize({b: r[mode] for b, r in targets.items()})
            for mode in ("noisy", "clean")
        },
    )
