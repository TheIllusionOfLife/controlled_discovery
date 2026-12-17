# Which features let an agent select a better experiment?

[Protocol](representation_protocol.md) · [Calibration](evidence/representation_calibration.json) · [Model calls](evidence/representation.jsonl) · [Expressions, diagnostic pairs and scores](evidence/representation.json)

**A small symbolic search learned a useful rule. The model rarely distinguished the alternatives.** Fitting 20 verified examples instead of three improved the symbolic learner's held-out accuracy by 5.07 percentage points. The same 20 examples gave the model a 0.27-point gain over seeing the readings without rewards. The model failed the prespecified criterion for social transfer.

## Why the formula matters

Suppose a possible observation leaves five laws in play. Two predict zero on a target, and three predict one. The recorded readings are the zero count and the total, in an order fixed within a block. Majority prediction would be correct for three of the five laws.

- The model returned `max(x,y)` in 41 of 48 blocks with real rewards, ignoring spaces. This gives five in the example. It always returns the group size. Summing over both possible outcomes and eight targets therefore gives the same total for every experiment. At the initial step that total is 64.
- The symbolic learner recovered `max(x,y-x)` or its swapped equivalent in every block. It gives three in the example. Summing it counts how many predictions would be correct after a probe, across all possible true laws and targets. Maximizing this quantity is a one-step greedy strategy. It need not be optimal over two steps.

The distinction matters even for two probes with identical readings under the previous representation. In block 1728, the first diagnostic pair gives the four counts `(48, 56, 56, 64)` for both B and C. Yet B yields 44 correct predictions out of 64 and C yields 43. Any rule using just those four values must give them equal scores. The new formula orders them correctly.

## Test results

All model proposals and control rules were frozen before the 48 new test panels were generated. Each block has eight switch tasks and eight Hamming-ball tasks. The original prediction decoder gets two adaptive probes and scores each possible true law uniformly. Exact recovery requires the correct local value for every unseen input size. The last column counts strict correct orderings of pairs where the four previous readings tie.

| Method | Accuracy | Switch | Ball | Valid / 48 | Exact / 48 | Pairs / 48 |
|---|---:|---:|---:|---:|---:|---:|
| Model, verified | 77.96% | 78.83% | 77.10% | 47 | 0 | 1 |
| Model, blind | 77.69% | 78.38% | 77.00% | 45 | 0 | 2 |
| Model, scrambled | 77.99% | 78.81% | 77.17% | 39 | 0 | 1 |
| Symbolic search, verified | 85.30% | 86.34% | 84.26% | 48 | 48 | 48 |
| Symbolic search, first three examples | 80.23% | 81.02% | 79.43% | 48 | 15 | 21 |
| Symbolic search, scrambled | 74.81% | 74.14% | 75.48% | 48 | 0 | 16 |
| First available | 77.95% | 78.78% | 77.11% | — | — | 0 |
| Earlier linear ranker | 82.90% | 83.41% | 82.38% | — | — | 0 |

The model wrote an expression in a bounded arithmetic language. Invalid expressions stayed in the analysis as first-available rules. The symbolic learner minimized absolute error over 3,532 expressions, breaking ties by length then lexical order. The earlier ranker used its usual 96 observations and four aggregate readings. Its training and evaluation interface differs from the formula learners.

| Comparison | Difference in points | Paired 95% interval | Wins / ties / losses | Sign p |
|---|---:|---:|---:|---:|
| Model verified − blind (primary) | +0.27 | −0.03 to +0.58 | 5 / 41 / 2 | 0.453 |
| Model verified − scrambled | −0.03 | −0.12 to +0.07 | 1 / 46 / 1 | 1.000 |
| Model verified − symbolic verified | −7.34 | −7.71 to −6.96 | 0 / 0 / 48 | <0.001 |
| Symbolic verified − first three | +5.07 | +4.00 to +6.15 | 33 / 15 / 0 | <0.001 |
| Symbolic verified − scrambled | +10.49 | +10.16 to +10.82 | 48 / 0 / 0 | <0.001 |
| Symbolic verified − earlier ranker | +2.40 | +1.99 to +2.82 | 47 / 1 / 0 | <0.001 |

Paired t intervals use the 48 blocks. Exact sign tests omit ties. Secondary comparisons have no multiplicity adjustment. The model missed both two-point gains and correctly separated only one of the required 24 pairs. We did not start a social-learning run.

## What the experiment establishes

A supplementary check gave the earlier approach an advantage by choosing the best of its 97 ranking directions separately for each block **after seeing test performance**. It averaged 84.82%. The frozen symbolic rule averaged 85.30%, a difference of +0.48 points (paired interval +0.35 to +0.61). This small advantage applies to the particular finite rule class and panels. It is separate from the larger improvement over the fitted linear ranker.

The engineer supplied the new measurements, the addition across targets and outcomes, and the local training signal. The symbolic procedure inferred the missing transformation under that decomposition. The 20 examples are the same underlying function across blocks, with two input orders. The independent panels tell us about transfer to new test instances under this setup. They cannot establish general representation discovery or growth in model intelligence.

**Next experiment.** Withhold the decomposition. Give the learner only whole-probe rewards and several possible ways to aggregate readings. Compare a search that infers the grouping and formula with a fixed grouping, a budget-matched random search and scrambled rewards. Require transfer on fresh task families and successful discrimination of equal-feature pairs. This would isolate how much of the current gain survives when the researcher supplies less of the solution.

## Reproduce

The 144 local model calls used 39,456 input and 1,204 output tokens. The earlier 24-block calibration was separate. All 384 method scores were checked against the original sequential simulator. From the repository root run

```sh
uv run python -c 'import json, representation; print(json.dumps(representation.calibration(), indent=2))' | diff - evidence/representation_calibration.json
uv run python representation.py --replay evidence/representation.jsonl | diff - evidence/representation.json
```

For a fresh run with the [local server](README.md#reproduce) and unused paths run

```sh
mkdir -p runs
uv run python representation.py runs/representation-new.jsonl > runs/representation-new.json
```

Reproduce the additional formula count and hindsight comparison with

```sh
uv run python - <<'PY'
import json
from statistics import mean
from discovery import accuracy, panel, compare
from search_control import masses
rows = json.load(open("evidence/representation.json"))["rows"]
print("max(x,y)", sum(r["results"]["real"]["expression"].replace(" ", "") == "max(x,y)" for r in rows))
directions = masses()
upper, symbolic = {}, {}
for r in rows:
    b = r["block"]
    tasks = panel(b)
    upper[b] = max(accuracy(tasks, (0, 0, *d)) for d in directions)
    symbolic[b] = r["results"]["symbolic"]["accuracy"]
print(mean(upper.values()), compare(symbolic, upper))
PY
```
