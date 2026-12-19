"""Enumerate three-generation chains with session turnover."""

from itertools import permutations, product
from relay import FIELDS, LABELS, main
from relay_content import field, options
from relay_sender import claim

ARMS = ("reset", "claim", "raw", "checked")


def remaining(events):
    valid = [k for k in range(3) if all((k == probe) == hit for probe, hit in events)]
    if not valid:
        raise ValueError("inconsistent observations")
    return valid


def worlds():
    return product(range(3), permutations(range(3)))


def observation(event):
    p, yes = event
    return FIELDS[p] + (" reliable" if yes else " noise")


def archive(arm, events, choice):
    if not events or arm == "reset":
        return "None"
    if arm == "claim":
        return claim(choice)
    if arm == "raw":
        return ", ".join(map(observation, events))
    if arm != "checked":
        raise ValueError("unknown archive")
    return "Only possible fields: " + ", ".join(FIELDS[j] for j in remaining(events))


def prompt(note, event, code):
    return f"Exactly one stable field is reliable. Checks are exact. Inherited claims may be wrong.\nArchive: {note}\nCurrent check: {observation(event)}\n{options(code)}\nChoose the reliable field. Guess if uncertain. Return only its code A, B or C."


def run(s):
    cache = {}

    def read(note, event, g):
        code = LABELS[g:] + LABELS[:g]
        msg = prompt(note, event, code)
        if msg not in cache:
            index = len(cache)
            result = field(code, s.query("26b", f"turnover/{index}", msg, seed=491))
            cache[msg] = (index, result)
        return cache[msg]

    chains = []
    for truth, seq in worlds():
        for arm in ARMS:
            events = []
            choice = None
            nodes = []
            for g, p in enumerate(seq):
                event = (p, p == truth)
                note = archive(arm, events, choice)
                index, choice = read(note, event, g)
                nodes.append(dict(request=index, field=choice))
                events.append(event)
            chains.append(dict(truth=truth, order=seq, arm=arm, nodes=nodes))
    summary = {}
    for a in ARMS:
        rows = [c for c in chains if c["arm"] == a]
        hits = [
            sum(c["nodes"][g]["field"] == c["truth"] for c in rows) for g in range(3)
        ]
        repeats = sum(
            x["field"] == y["field"]
            and x["field"] is not None
            and x["field"] != c["truth"]
            for c in rows
            for x, y in zip(c["nodes"], c["nodes"][1:])
        )
        summary[a] = dict(
            hits=hits,
            bit_accuracy=[0.5 + n / 36 for n in hits],
            repeated_errors=repeats,
        )
    return dict(summary=summary, chains=chains)


if __name__ == "__main__":
    main(run)
