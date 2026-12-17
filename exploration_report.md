# Does the model guide exploration?

[Protocol](exploration_protocol.md) · [Calibration](evidence/exploration_calibration.json) · [Calls](evidence/exploration.jsonl) · [Scores](evidence/exploration.json)

**The model finished 0.28 percentage points below random search.** It had exactly two distinct candidates in each block, just like the random policy. An engineered statistical guide finished 4.50 points above random using the same candidate and validation budgets.

## How the test works

Each block has 12 rules with different probe paths on practice tasks. Each agent proposes two rules without replacement. Both compete on the same 24 development problems. The one with higher development accuracy advances, with ties going to the first proposal. The random comparison averages over all 132 ordered pairs. It represents the expected performance of a two-proposal search. The statistical guide ranks all 12 by agreement with the observed ordering of rewards within menus. Computational costs differ.

On 24 separate calibration blocks, random search scored 79.07%, the statistical guide reached 83.39% and the best available method in hindsight reached 84.31%. That left enough room for the planned two-point improvement. We then froze the protocol and collected 48 new paired blocks with 16 unseen switch and Hamming-ball tasks each. Test accuracy averages over all eight possible laws.

| Guide | Mean of two proposals | Development winner |
|---|---:|---:|
| Model with correct rewards | 76.40% | 78.71% |
| Model with scrambled rewards | 77.32% | 79.55% |
| Uniform random expectation | 76.30% | 78.99% |
| Statistical guide | 81.99% | 83.49% |

| Correct rewards minus comparison | Difference in points | Paired 95% interval | Wins / ties / losses | Sign p |
|---|---:|---:|---:|---:|
| Random, after selection (primary) | −0.28 | −1.71 to +1.15 | 24 / 0 / 24 | 1.000 |
| Scrambled, after selection | −0.84 | −1.63 to −0.05 | 3 / 38 / 7 | 0.344 |
| Statistical, after selection | −4.78 | −6.14 to −3.42 | 3 / 12 / 33 | <0.001 |
| Random, before selection | +0.10 | −1.06 to +1.25 | 22 / 0 / 26 | 0.665 |
| Scrambled, before selection | −0.92 | −1.70 to −0.15 | 1 / 36 / 11 | 0.006 |
| Statistical, before selection | −5.59 | −6.74 to −4.44 | 4 / 2 / 42 | <0.001 |

Both required gains missed the two-point threshold. Intervals are approximate paired t intervals over blocks. Sign tests ignore ties and measure consistency of direction. Secondary comparisons have no multiplicity adjustment. The statistical guide beat random expectation after selection in all 48 blocks (mean +4.50 points, 95% interval +3.97 to +5.03).

## What went wrong?

The model proposed the same unordered pair with correct and scrambled records in 36 of 48 blocks. A descriptive check found that with correct rewards, A, B or C accounted for 85 of 96 choices. The first displayed method was chosen only 10 times. Labels, display order and decoding order were randomized separately. This concentration points to letter preference as a plausible limitation of this constrained interface. It does not isolate its causal effect. The model had no ability to repeat an earlier candidate, and neither condition saw development scores while proposing.

The statistical guide demonstrates that practice rewards carried useful information. The next study asks the model to construct a formula directly from finer observations. This removes the letter interface and permits distinctions the previous features discard.

## Reproduction

The 192 local calls used 255,964 input and 768 output tokens. All 576 test scores matched the original sequential simulator. Replay also reconstructs the 132 possible random searches per block. From the repository root run

```sh
uv run python -c 'import json, exploration; print(json.dumps(exploration.calibration(), indent=2))' | diff - evidence/exploration_calibration.json
uv run python exploration.py --replay evidence/exploration.jsonl | diff - evidence/exploration.json
uv run python - <<'PY'
import json
from collections import Counter
from discovery import compare
rows = json.load(open("evidence/exploration.json"))["rows"]
for field in ("label", "display", "enum"):
    print(field, Counter(p[field] for r in rows for p in r["positions"]["real"]))
print(compare(*[{r["block"]: r["after"][a] for r in rows} for a in ("ranked", "random")]))
PY
```

For fresh inference with the [local server](README.md#reproduce) and unused paths run

```sh
mkdir -p runs
uv run python exploration.py runs/exploration-new.jsonl > runs/exploration-new.json
```
