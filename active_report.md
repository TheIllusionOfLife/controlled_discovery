# Can a learner choose informative tests for a combined method?

[Protocol](active_protocol.md) · [271 local calls](evidence/active26.jsonl) · [Queries, feedback, frozen rules and paired scores](evidence/active26.json)

**Two measurements improved prediction from 68.75% to 85.42%.** Using
two random measurements on exactly the same shortlist reached 80.48%.
The paired gain of 4.94 points was positive but fell just short of the
prespecified five-point criterion. Sequential private practice yielded
the same learned components as independent practice in every block.

## The experiment

A device can respond when both underlying conditions hold, when at least
one holds, or when exactly one holds. The model never receives the name
of the hidden circuit. One learned test detects responsiveness to the
switch. Another detects a repeating clock. Two other sensors are irrelevant.

Gemma 4 26B ranks three of five offered programs before seeing any joint
outcomes. The computer lists the three predictions for each available
experiment. Gemma chooses two measurements in sequence, seeing only the
answers it requested. The interpreter drops contradictions and retains
the highest-ranked surviving rule. If none survives, the first rule with
the fewest errors wins. Only that program runs on eight unseen inputs.

This is a binary prediction task with one observation per query. The
[previous task](composition_report.md) asked for a device index after
two supplied demonstrations. Its scores are not a before-and-after
baseline for this experiment.

## Three separate decisions

| Condition | Both | At least one | Exactly one | Mean |
|---|---:|---:|---:|---:|
| Independent methods, adaptive tests | 86.46% | 87.50% | 82.29% | 85.42% |
| Sequential private methods, adaptive tests | 86.46% | 87.50% | 82.29% | 85.42% |
| Rotated feedback for the partner | 71.88% | 76.04% | 53.12% | 67.01% |
| First proposal before testing | 58.33% | 82.29% | 65.62% | 68.75% |
| Same shortlist, random pair expectation | 78.20% | 85.04% | 78.20% | 80.48% |
| Greedy split, five offered forms | 98.96% | 86.98% | 93.75% | 93.23% |
| Greedy split, 80 unrestricted forms | 59.17% | 58.23% | 50.00% | 55.80% |
| Greedy split, three true-component combinations | 100% | 100% | 100% | 100% |

| Adaptive exchange minus comparison | Points | Paired 95% interval | Wins / ties / losses | Sign p |
|---|---:|---:|---:|---:|
| Initial proposal | +16.67 | +14.12 to +19.21 | 24 / 0 / 0 | <.001 |
| Rotated partner | +18.40 | +14.00 to +22.80 | 21 / 3 / 0 | <.001 |
| Exact random expectation | +4.94 | +2.87 to +7.00 | 19 / 0 / 5 | .0066 |
| Private practice | 0.00 | 0.00 to 0.00 | 0 / 24 / 0 | All tied |
| Greedy split on five | −7.81 | −10.81 to −4.82 | 0 / 6 / 18 | <.001 |

1. **Transfer passed.** The rule worked on new inputs after evidence and
   beat both the untested proposal and the corrupted-feedback control.
   This is system-level transfer under the supplied grammar and executor.
2. **Active choice missed the threshold.** The positive interval supports
   an advantage over random sampling here. The estimate did not reach
   the required magnitude. Random sampling also gains from elimination.
3. **Social advantage was unidentifiable.** All 24 pairs of methods
   coincided across the private and independent arms. Identical prompts
   and seeds shared recorded responses. Their difference is mechanically
   zero. This cannot establish equivalence of learning with and without
   peers in other settings.

Each comparison uses 24 paired blocks, averaging the three laws and eight
held-out inputs within each block. Reported t intervals are approximate,
and tests are exploratory. Contrasts use unrounded scores.

## Where the information went

In the exchange arm the two component rules were correct in 23 of 24
blocks. Across 72 block–law cases, the five offered forms contained the
true function in 69. Only 40 shortlists of three still contained it.
The final program recovered the exact function on all 16 inputs in 36
cases. Seven cases exhausted the shortlist. The corresponding counts
for rotated feedback were 2 correct component pairs, 2 shortlists with
the truth, 2 recoveries and 22 exhausted shortlists. Predicting individual
bits correctly is easier than identifying a whole law.

The following **additional diagnostics** explain the difference between
the stages. They are descriptive and reuse the same data.

- Gemma chose an informative first test in all 72 cases. A second
  measurement could separate leading candidates in 43 cases. Gemma
  chose such a measurement in 26. The second query changed across the
  hidden worlds in 12 of 24 blocks. Final rules differed from the first
  proposal in 36 cases.
- With a common greedy split policy and uniform final tie averaging,
  all five offered forms beat all 80 by 37.43 points (approximate paired
  interval +35.01 to +39.85). This is evidence for a useful restriction
  of the search space. Independent and private histories supply the
  same restriction. The 80-form control is also sensitive to its prior
  and the parity split, which aliases some functions on the query pool.
- Under that same greedy policy, Gemma's three candidates reached
  87.50%. Averaging the ten possible three-candidate subsets reached
  88.00% with expected truth coverage 41.4/72. The observed shortlist
  provides little indication of improvement over uniform pruning.

A useful next test is to keep all five forms until a measurement refutes
one and let the model pick experiments with that richer prediction table.
Compare with the current shortlist policy and greedy splitting on fresh
blocks. To study social origin separately, first establish settings where
independent histories change the available proposals at equal cost.

## Cost and replay

All arms have five logical calls per world. Across 72 worlds per arm
that gives 360 uses each, including common acquisition and first queries.
Counting repeated uses, exchange consumed 47,577 input and 1,576 output
tokens, private 48,513 and 1,573, rotated 47,661 and 1,635. The 271
physical calls used 36,397 input and 1,188 output tokens. A loopback
server disconnected after 24 completed calls. The pinned local server
resumed at request 25 after validation. The prefix was byte-identical.
No completed response was redrawn.

For a fresh run use the [pinned settings](series26_protocol.md) and a new
path without `--replay`. The replay verifies every model request and
recomputes decisions, controls and scores. The second command reproduces
the extra diagnostics from the stored histories.

```sh
uv run python series26.py active --replay evidence/active26.jsonl | diff - evidence/active26.json
uv run python - <<'PY'
import json
from collections import Counter
from active import OPS, matrix, panel, best

data = json.load(open("evidence/active26.json"))
counts = Counter()
for b, h in data["histories"].items():
    exchange = h["arms"]["exchange"]
    forms = exchange["shortlist"]
    grid = matrix(forms, panel(int(b), False))
    for op in OPS:
        trial = exchange["laws"][op]
        observed = {}
        for step, q in enumerate(trial["queries"]):
            leaders, _ = best(grid, observed)
            def split(i):
                return len({grid[k][i] for k in leaders}) > 1
            if any(split(i) for i in range(8) if i not in observed):
                counts["opportunities", step] += 1
                counts["used", step] += split(q)
            observed[q] = trial["steps"][step]["answer"]
        counts["changed"] += trial["program"] != forms[0]
    counts["adaptive blocks"] += len({t["queries"][1] for t in exchange["laws"].values()}) > 1
print(counts)
from statistics import mean
from discovery import compare
def metric(name):
    return {int(b): mean(v[name] for v in row.values()) for b,row in data["scores"].items()}
contrast = compare(metric("restricted"),metric("full"))
print("Five minus 80", [round(100*contrast[k],2) for k in ("mean","low","high")])
from itertools import combinations
from active import catalog, predict, greedy_score, outcomes

# Compare scopes under one fixed selector and uniform final tie averaging.
fit, control, coverage, prefix = [], [], [], []
for b, history in data["histories"].items():
    exchange = history["arms"]["exchange"]
    chosen = exchange["shortlist"]
    offered = catalog(history["first"][1], exchange["second"][1])
    pool, test = panel(int(b), False), panel(int(b), True)
    for op in OPS:
        truth = outcomes(int(b), pool, op)
        hidden = outcomes(int(b), test, op)
        def assess(forms):
            scores = [mean(predict(w, x) == y for x, y in zip(test, hidden)) for w in forms]
            return greedy_score(matrix(forms, pool), truth, scores)
        fit.append(assess(chosen))
        triplets = list(combinations(offered, 3))
        control.append(mean(assess(t) for t in triplets))
        coverage.append(mean(truth + hidden in matrix(t, pool + test) for t in triplets))
        prefix.append(truth + hidden in matrix(offered, pool + test))
print("Trained vs uniform triplet, greedy selection", mean(fit), mean(control))
print("Expected uniform coverage and offered coverage", sum(coverage), sum(prefix))
PY
```
