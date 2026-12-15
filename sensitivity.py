"""Post-hoc sensitivity to the sampled true law. No new model calls."""

import json
from functools import lru_cache
from pathlib import Path
from statistics import mean

from procedures import ARMS, BLOCKS, compile_rule, transfer_task


def tree_score(task, rule):
    """Sum correct target bits over all possible true laws under a uniform prior."""

    @lru_cache(maxsize=None)
    def best(alive, available):
        if not alive:
            return 0
        if len(available) == 6:
            ones = [sum(task.laws[i][j] == "1" for i in alive) for j in range(8, 16)]
            return sum(max(n, len(alive) - n) for n in ones)

        def value(probe):
            remaining = tuple(k for k in available if k != probe)
            return sum(
                best(tuple(i for i in alive if task.laws[i][probe] == bit), remaining)
                for bit in "01"
            )

        if rule is None:
            return max(value(k) for k in available)

        def rank(probe):
            n = sum(task.laws[i][probe] == "1" for i in alive)
            return rule(len(alive) - n, n)

        return value(max(available, key=rank))

    correct = best(tuple(range(8)), tuple(range(8)))
    best.cache_clear()
    return correct / 64


def exact(task, expression):
    try:
        rule = compile_rule(expression)
    except ValueError:
        rule = compile_rule("0")
    return tree_score(task, rule)


def upper_bound(task):
    """Planner can see each candidate's target predictions but never the true index."""
    return tree_score(task, None)


def analyze(data=None):
    if data is None:
        data = json.loads(Path("evidence/procedures.json").read_text())
    rules = {(r["block"], r["arm"]): r["rule"] for r in data["trajectories"]}
    scores = {arm: [] for arm in (*ARMS, "first", "balanced", "target_aware_bound")}
    for block in range(BLOCKS):
        tasks = [transfer_task(900000 + 64 * block + i) for i in range(64)]
        expressions = {arm: rules[block, arm] for arm in ARMS}
        expressions.update(first="0", balanced="-abs(x-y)")
        for arm, expression in expressions.items():
            scores[arm].append(mean(exact(task, expression) for task in tasks))
        scores["target_aware_bound"].append(mean(map(upper_bound, tasks)))
    return {arm: dict(mean=mean(v), blocks=v) for arm, v in scores.items()}


if __name__ == "__main__":
    print(json.dumps(analyze(), indent=2))
