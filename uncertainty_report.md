# Can an investigator correct a misleading observation?

[Protocol](uncertainty_protocol.md) · [Calibration](evidence/uncertainty_calibration.json) · [Main results and trajectories](evidence/uncertainty.json)

**Yes, in this finite symbolic task.** With the same four planned measurements, likelihood weighting chose an optimal experiment on 98.78% of new systems under small errors. Irreversible elimination reached 81.73% and a reversible exact-match vote reached 87.89%. The gain over elimination was **17.06 percentage points** (paired 95% interval +10.46 to +23.65).

The [previous study](inquiry_report.md) assumed that every reported reward was correct. Here all learners face the same errors at the same observation numbers. They learn one of three hidden objectives using a fixed set of 15,744 possible explanations. We assessed the frozen rules on 16 new systems in each of 48 blocks. The three objectives within a block share the panel. The analysis uses 48 paired units.

## Why updating matters

Elimination discards every explanation inconsistent with the latest report. If that would empty the set, it ignores that report and records a contradiction. Voting reconsiders every explanation and counts exact matches. Likelihood weighting also reconsiders every explanation but uses the magnitude of its mistakes. With the chosen error model a discrepancy of one makes an explanation seven times less likely than an exact match. A discrepancy of two makes it 49 times less likely.

The maximum-weight program also minimizes total absolute error. The comparison supports keeping alternatives available and using error sizes under this noise model. It cannot distinguish a Bayesian implementation from an equivalent absolute-error optimizer.

### Identical planned queries

The primary condition independently perturbed each reported reward with probability 25%. Of 576 distinct observation positions across the 48 blocks and three objectives, 137 had nonzero errors and 119 differed by just one unit. The table reports the fraction of new systems where a rule selected a probe maximizing the true objective. Ties count as correct.

| Update | After 1 | After 2 | After 3 | After 4 | Exact panels¹ | Target bits² |
|---|---:|---:|---:|---:|---:|---:|
| Elimination | 26.00% | 60.46% | 76.74% | 81.73% | 111 / 144 | 81.52% |
| Voting | 26.00% | 60.07% | 82.34% | 87.89% | 123 / 144 | 82.01% |
| Likelihood weighting | 25.78% | 81.03% | 95.96% | 98.78% | 142 / 144 | 83.59% |

¹ Exact panels require the final rule to predict all 128 clean probe rewards in a block for one objective. ² Target-bit accuracy uses the original decoder after two adaptive probes under the accuracy objective only. Weighting improved this downstream score by 2.08 points over elimination (+0.92 to +3.23). Differences are calculated before rounding.

| Comparison under small errors | Difference in points | Paired 95% interval | Wins / ties / losses | Sign p |
|---|---:|---:|---:|---:|
| Weighted − elimination, planned (primary) | +17.06 | +10.46 to +23.65 | 21 / 26 / 1 | <0.001 |
| Weighted − voting, planned | +10.89 | +5.33 to +16.46 | 14 / 34 / 0 | <0.001 |
| Weighted − elimination, random | +16.45 | +10.32 to +22.57 | 22 / 25 / 1 | <0.001 |
| Weighted − elimination, active | +18.06 | +11.08 to +25.03 | 23 / 24 / 1 | <0.001 |
| Active − planned, weighted | +0.52 | −1.73 to +2.78 | 2 / 45 / 1 | 1.000 |
| Active − random, weighted | +5.95 | +1.82 to +10.07 | 11 / 36 / 1 | 0.006 |

The primary criterion passed. Averaging the first four checkpoints gave a 14.16-point gain over planned elimination (+10.10 to +18.22). With clean measurements, all three planned methods chose optimal probes on every test system by step four. Active methods can query different options, so comparing their updates also captures changes in the chosen measurements.

## A wrong first reading

In a separate intervention we changed the first measurement by one unit and gave three clean measurements afterward. In every planned run the first rule failed to predict the entire held-out reward panel correctly. Recovery required a final rule that predicted all 128 rewards exactly and contradicted the first reported value.

| Planned update | Recovered | Final optimal choices |
|---|---:|---:|
| Elimination | 26 / 144 | 31.55% |
| Voting | 133 / 144 | 93.32% |
| Likelihood weighting | 144 / 144 | 100.00% |

Weighting improved recovery over elimination by 81.94 points (+75.97 to +87.92). In 116 runs at least one program matched the misleading first report. Elimination then permanently excluded the correct explanation. In the other 28, every program contradicted the first report and the baseline ignored it. All 26 elimination recoveries occurred in that subset. This structural limitation makes voting the more informative reversible comparison.

## When does active investigation help?

Here all three policies use likelihood weighting. The active policy updates the next question after seeing the previous answer. The planned sequence uses predicted disagreement before any answers arrive. Random chooses four options without replacement from the same pool.

| Error condition | Random | Planned | Active |
|---|---:|---:|---:|
| Clean | 95.01% | 100.00% | 100.00% |
| Small errors | 93.36% | 98.78% | 99.31% |
| Wrong first reading | 98.70% | 100.00% | 100.00% |
| Eightfold errors | 74.61% | 82.07% | 90.32% |

The prespecified active criterion required a gain of at least two points with a positive lower interval endpoint against both planned and random policies under small errors. It failed against planning. Averaged over all four checkpoints, the advantage over planning was 1.20 points (−1.37 to +3.78).

**Stress finding.** Multiplying the same errors by eight while keeping the learner unchanged produced an 8.25-point active advantage over planning (+3.26 to +13.23, 17 wins, 24 ties and 7 losses, sign p = 0.064). A supplementary paired comparison found the active advantage increased by 7.73 points relative to small errors (+2.18 to +13.27). At the same time planned voting scored 87.33%, above planned weighting at 82.07%. The weighted-minus-voting interval spans zero (−10.91 to +0.41). This stress test was added after calibration and before the main run. It warrants independent replication.

## Scope and next test

These are approximate paired t intervals. Two-sided exact sign tests omit ties. Secondary comparisons have no multiplicity adjustment. The learner knew the primary error model. The same unit perturbation has different meaning across objectives, particularly for elimination rewards that come in multiples of eight. Random uses one common order per block. No language model or social interaction was involved.

The main bottleneck is now the investigator-supplied reliability model. A follow-up could hide the frequency and size of errors, compare a learner that estimates reliability with fixed weighting and voting, and reserve new blocks for a direct replication of the active advantage under large errors.

## Reproduction

From the [pinned environment](README.md#reproduce) the following commands regenerate all query histories and scores from scratch. Each output contains a summary and one compact record per block. The separate verification run checked all 16,128 observations and checkpoint scores across 960 distinct practice and test systems, including 5,376 two-probe evaluations through the original sequential decoder.

```sh
uv run python uncertainty.py --calibrate | diff - evidence/uncertainty_calibration.json
uv run python uncertainty.py | diff - evidence/uncertainty.json
```

Recompute the observed error frequencies, first-report diagnostic and supplementary paired interaction with

```sh
uv run python - <<'PY'
from collections import Counter
from json import load
from discovery import compare
from uncertainty import series
rows = load(open("evidence/uncertainty.json"))["rows"]
print(Counter(e for r in rows for tape in r["noise"].values() for e in tape["noise"]))
print(Counter((arms["hard_planned"][0]["contradiction"], arms["hard_planned"][-1]["recovered"])
              for r in rows for arms in r["runs"]["shock"].values()))
def benefit(condition):
    active = series(rows, condition, "soft_active")
    planned = series(rows, condition, "soft_planned")
    return {b: active[b] - planned[b] for b in active}
effect = compare(benefit("stress"), benefit("noise"))
print({k: effect[k] for k in ("mean","low","high","sign_p")})
PY
```
