# Does choosing the next experiment accelerate learning?

[Frozen protocol](inquiry_protocol.md) · [Calibration](evidence/inquiry_calibration.json) · [Results and query histories](evidence/inquiry.json)

**Selecting informative experiments improved transfer. A sequence planned in advance captured most of the gain.** Across the first four observations, active inquiry chose an optimal probe on 78.07% of new systems. The corresponding rates were 73.14% for random sampling, 68.46% for fixed order and 77.25% for advance planning.

## What changed

The [previous experiment](aggregate_report.md) left one block with two explanations after 32 rewards. The new study asks how much a learner can discover if it chooses just four of 32 available measurements. It starts with the same 15,744 candidate programs. Each answer rules out every program that predicted a different value. A common seeded order resolves ties among survivors.

The active policy chooses the measurement that minimizes the expected number of surviving programs, assuming all remaining candidates are equally likely. The planned policy uses the joint predictions of all programs to choose a sequence before seeing any answers. They always start with the same measurement. Random sampling chooses without replacement. Fixed order uses the first four options from one practice menu.

Each block contains three separate runs with different hidden goals. One rewards accurate majority predictions. Another penalizes unresolved disagreement between candidate laws about the targets. The third rewards separating as many pairs of laws as possible. The learner sees one integer per measurement and does not know the goal name. All policies get the same anonymous observations and the same initial program predictions.

## How quickly knowledge transferred

After each observation, the surviving rule with highest tie priority chooses a probe on 16 new systems. An optimal choice earns credit even if another probe ties it. The primary metric averages those choices over the four checkpoints and three objectives within each of 48 fresh blocks. **This measures choosing a useful experiment.** Prediction accuracy after running two probes is reported separately below.

| Policy | After 1 | After 2 | After 3 | After 4 | Mean |
|---|---:|---:|---:|---:|---:|
| Active | 28.52% | 83.77% | 100.00% | 100.00% | 78.07% |
| Planned | 28.52% | 83.55% | 97.44% | 99.48% | 77.25% |
| Random | 28.08% | 77.46% | 91.19% | 95.83% | 73.14% |
| Fixed | 28.86% | 74.52% | 83.20% | 87.24% | 68.46% |

| Active minus comparison | Difference in points | Paired 95% interval | Wins / ties / losses | Sign p |
|---|---:|---:|---:|---:|
| Random (primary) | +4.93 | +2.95 to +6.91 | 34 / 0 / 14 | 0.006 |
| Fixed | +9.61 | +4.94 to +14.28 | 31 / 1 / 16 | 0.040 |
| Planned | +0.82 | −1.30 to +2.95 | 17 / 16 / 15 | 0.860 |

The primary criterion passed against random and fixed order. The separate criterion for adapting to answers missed the two-point threshold and its interval includes zero. A supplementary comparison found planning ahead gained 4.10 points over random sampling (95% interval +1.68 to +6.53). The results leave room for a modest additional benefit of adaptation.

The 48 blocks are the paired units. Each random score averages 16 independent orders within the block, each with its own four-label budget. No evidence is pooled across runs. Intervals are approximate paired t intervals. Two-sided exact sign tests omit ties. Secondary comparisons have no multiplicity adjustment.

## Why the objective matters

| Policy | Accuracy goal | Conflict goal | Elimination goal | Actual target-bit accuracy¹ |
|---|---:|---:|---:|---:|
| Active | 78.48% | 82.39% | 73.34% | 81.57% |
| Planned | 74.02% | 81.90% | 75.81% | 81.13% |
| Random | 71.21% | 79.89% | 68.32% | 80.74% |
| Fixed | 60.97% | 78.19% | 66.21% | 79.63% |

¹ Only the accuracy objective uses the original two-probe prediction metric here. The frozen program selects two probes adaptively and a majority decoder predicts eight target bits. Scores average over all possible true laws and all four checkpoints. Active inquiry gained **0.83 points** over random (95% interval +0.46 to +1.19) and 0.44 over planning (+0.04 to +0.84). Neither reached two points.

On optimal probe selection, active inquiry led planning by 4.46 points for the accuracy goal but trailed by 2.47 for elimination. These exploratory differences suggest that the kinds of questions worth asking depend on the objective.

## What happened to competing explanations?

After two observations, 74.31% of active runs had a single surviving program, versus 65.97% for planned, 62.85% for random and 59.72% for fixed. After three, all 144 active block–objective combinations had a unique survivor. Each predicted all eight probe rewards exactly on every test system. The three objectives share the same 48 blocks.

The mean capped identification time was 2.26 observations for active, 2.42 for planned, 2.57 for random and 2.91 for fixed. Remaining ambiguity at the four-observation limit receives a score of five. The active advantage over planning on this secondary measure was 0.16 observations (95% interval 0.05 to 0.27).

In block 1921, every active run first chose option 13, numbering from zero. The accuracy reward of 38 left six candidates, so the learner chose option 27 next. The conflict reward of −74 left three candidates, leading to option 12. The elimination reward of 96 left 149 candidates, leading to option 5. Across all runs the second active probe differed from the planned one in 122 of 144 cases. Adapting changed behavior frequently even though aggregate performance remained close.

## Limits and next test

These are noiseless objectives exactly expressible in a finite language. Four answers are cheap in this simulation, and each policy has access to 503,808 program predictions over the unlabeled pool. Equal observation budgets do not equalize the cost of ranking options. The investigator supplied the selection criterion, the candidate language and the three reward functions. This study demonstrates efficient identification under those conditions. It does not establish that an agent learned how to investigate or that model weights improved.

The next test should challenge the assumption that every reward is exact. Give active and planned policies the same noisy measurements, replace irreversible elimination with uncertainty-weighted updates and compare transfer at a fixed observation budget. Include the original exact-elimination policy to quantify the cost of discarding a good explanation too early.

## Reproduction

Use the [pinned offline environment](README.md#reproduce). Both commands refit the learners, regenerate panels and compare raw histories and scores. Each file contains a summary followed by one compact JSON record per block inside the rows array. Query indices address the 32 practice options. Winner indices address the program list returned by aggregate.space().

```sh
uv run python inquiry.py --calibrate | diff - evidence/inquiry_calibration.json
uv run python inquiry.py | diff - evidence/inquiry.json
```

A separate audit recomputed all 10,944 observed rewards, checked the consistency of each winner with all answers it had received, and reconstructed optimal-choice rates and exact reward recovery. The original sequential simulator reproduced the 3,648 two-probe checkpoint scores for the accuracy objective. These counts include repeated random trajectories. All 192 practice and 768 evaluation law tables were distinct.

To reproduce the supplementary planned comparison and count of changed second probes, run

```sh
uv run python - <<'PY'
import json
from statistics import mean
from discovery import compare
from inquiry import GOALS
rows = json.load(open("evidence/inquiry.json"))["rows"]
def pooled(arm):
    return {r["block"]: mean(s["optimal"] for g in GOALS for s in r["scores"][g][arm]) for r in rows}
contrast = compare(pooled("planned"), pooled("random"))
print({k:contrast[k] for k in ("mean","low","high","sign_p")})
print("Different second probes",sum(t["active"][0][1]["query"] != t["planned"][0][1]["query"]
                                   for r in rows for t in r["traces"].values()))
PY
```
