"""Evaluator only. The model sees menus of possible outcomes, never the key."""

from dataclasses import dataclass
from hashlib import sha256
from math import log2
from random import Random

LABELS = "ABCDEFGH"
FAMILIES = {
    "exposure": ("threshold",),
    "development": ("interval",),
    "test": ("parity", "circuit"),
}


def digest(text):
    return sha256(text.encode()).hexdigest()


def split(column):
    return -sum(p * log2(p) for b in "01" if (p := column.count(b) / len(column)))


@dataclass(frozen=True)
class Task:
    family: str
    laws: tuple[str, ...]
    answer: int

    def menu(self, alive, used):
        return {
            k: "".join(self.laws[i][j] for i in alive)
            for j, k in enumerate(LABELS)
            if k not in used
        }


def law(family, rng):
    # Each law maps four binary inputs to one deterministic bit.
    masks = rng.sample([1, 2, 4, 8], 4)
    a, b, c, d = masks
    if family == "threshold":
        w = [rng.choice([-2, -1, 1, 2]) for _ in masks]
        cut = rng.randrange(-2, 3)

        def rule(x):
            return sum(v for v, m in zip(w, masks) if x & m) >= cut
    elif family == "interval":
        low, high = sorted(rng.sample(range(16), 2))

        def rule(x):
            return low <= x <= high
    elif family == "parity":
        mask = rng.randrange(1, 16)

        def rule(x):
            return (x & mask).bit_count() % 2
    elif family == "circuit":

        def rule(x):
            return bool(x & a and x & b) ^ bool(x & c or x & d)
    else:
        raise ValueError(family)
    flip = rng.randrange(2)
    return "".join(str(int(rule(x)) ^ flip) for x in range(16))


def generate(stage, seed):
    if stage not in FAMILIES:
        raise ValueError(stage)
    rng = Random(f"discovery-v1/{stage}/{seed}")
    families = FAMILIES[stage]
    family = families[seed % len(families)]
    pool = sorted({law(family, rng) for _ in range(192)})
    for _ in range(256):
        indices = rng.sample(range(16), 16)
        rows = {}
        for row in rng.sample(pool, len(pool)):
            mapped = "".join(row[i] for i in indices)
            rows.setdefault(mapped[8:], mapped)
        if len(rows) >= 8:
            laws = tuple(rng.sample(list(rows.values()), 8))
            if len({row[:8] for row in laws}) == 8:
                return Task(family, laws, rng.randrange(8))
    raise RuntimeError(f"cannot construct {family} task for {seed}")


def majority(column):
    return str(int(column.count("1") * 2 > len(column)))


def play(task, choose, emit):
    alive = list(range(8))
    used = []
    bits = 0.0
    for _ in range(2):
        menu = task.menu(alive, used)
        key = choose(menu.copy())
        if key not in menu:
            raise ValueError(f"invalid or repeated experiment {key!r}")
        used.append(key)
        column = menu[key]
        bits += split(column)
        emit(
            dict(
                event="commit",
                probe=key,
                menu=menu,
                prediction=majority(column),
                bits=split(column),
            )
        )
        outcome = task.laws[task.answer][LABELS.index(key)]
        alive = [i for i, bit in zip(alive, column, strict=True) if bit == outcome]
        emit(
            dict(
                event="observe",
                probe=key,
                outcome=outcome,
                remaining=len(alive),
                tool_calls=1,
            )
        )
    prediction = "".join(
        majority("".join(task.laws[i][j] for i in alive)) for j in range(8, 16)
    )
    emit(dict(event="predict", prediction=prediction))
    truth = task.laws[task.answer][8:]
    return dict(
        score=sum(a == b for a, b in zip(prediction, truth, strict=True)) / 8,
        bits=bits,
        truth=truth,
    )
