# What helped after an early mistake?

[Protocol](delayed_protocol.md) · [768 Gemma 4 26B calls](evidence/delayed26.jsonl) · [All trees, choices and scores](evidence/delayed26.json) · [Error-location audit](evidence/delayed26-audit.json)

**Keeping five candidates raised accuracy from 78.92% to 83.78%.**
Gemma's measurements beat uniform random sampling by 3.03 points.
Delaying elimination did little on average. Carrying over method scores
failed a test that turned out to have too little room for improvement.

Each of 24 targets has three possible hidden laws. We average over the
laws within each target. Each measurement independently flips with 10%
probability. All eight answer paths contribute their exact probability.
Accuracy is the fraction of correct predictions on eight unmeasured
inputs. Clean scores use the same frozen decisions with reliable answers.

## Primary comparisons

| Condition | Noisy | Clean |
|---|---:|---:|
| Five candidates, delayed elimination | 83.78% | 88.89% |
| Three candidates, delayed elimination | 78.92% | 82.29% |
| Five candidates, immediate elimination | 84.01% | 89.24% |
| Five candidates, random triple | 80.75% | 84.77% |
| Five candidates, first two measurements only | 80.56% | 84.72% |
| Previous three-candidate procedure, two measurements | 79.17% | 82.99% |

| Noisy difference | Points | Paired 95% interval | Wins / ties / losses | Sign p |
|---|---:|---:|---:|---:|
| Five minus three | +4.86 | +2.24 to +7.49 | 18 / 2 / 4 | .0043 |
| Delayed minus immediate | −0.23 | −1.78 to +1.32 | 10 / 5 / 9 | 1 |
| Gemma minus random | +3.03 | +1.65 to +4.42 | 21 / 0 / 3 | <.001 |
| Memory minus blind | −0.24 | −0.83 to +0.35 | 2 / 20 / 2 | 1 |
| Memory minus rotated | −0.31 | −0.93 to +0.31 | 1 / 20 / 3 | .625 |
| Memory minus uniform | +0.97 | +0.11 to +1.83 | 17 / 1 / 6 | .0347 |

Retention and active choice passed the two-point and positive-lower-bound
screens. Delay and carry failed. The previous study used a five-point
screen for active choice. This study changed the budget, noise and
screen before inference. The current effect would miss that older bar.
Intervals describe variation across the 24 paired blocks. The 72 laws
and their branches are dependent. There is no multiplicity correction.

## What explains the gain?

These diagnostics are exploratory. A candidate counts as exact if it
matches the hidden rule on all 16 inputs. Five slots included an exact
rule in 57 of 72 cases. The first three included one in 32. Grouping the
cases by coverage gives the following decomposition of Five minus Three.

| Exact rule available | Cases | Mean change |
|---|---:|---:|
| Only among five | 25 | +15.85 points |
| In both lists | 32 | −1.41 points |
| In neither list | 15 | −0.08 points |

The gain concentrates where pruning removed a correct answer. More
candidates also change the questions and can introduce distractors.
The group averages describe this panel and do not isolate a causal
effect within each group. The counts and differences can be reconstructed
with `delayed_audit.check` for each target and operator, grouping by
`full` and `short` and averaging `five` minus `three`.

When only the **first** answer flipped, delayed elimination reached
67.36% versus 60.42% for immediate elimination. That event has probability
8.1%. The advantage disappeared in the full distribution. On Gemma's
delayed query trees, changing only the final decision to immediate
elimination gave 83.58% versus 83.78%. On the immediate trees, switching
to delayed decisions gave 84.16% versus 84.01%. After two observations a
candidate two errors behind cannot catch up in one more measurement.
This budget cannot establish that the particular 81-fold cutoff is
better than keeping all likelihoods.

## Can previous performance guide a new experiment?

| Method selection or fixed procedure | Noisy | Clean |
|---|---:|---:|
| Gemma with true source performance | 86.51% | 92.01% |
| Gemma without source performance | 86.74% | 92.36% |
| Gemma with reassigned performance | 86.82% | 92.36% |
| Uniform over four methods | 85.54% | 90.71% |
| A · balance probability mass | 87.40% | 93.06% |
| B · balance survivor counts | 85.39% | 90.62% |
| C · separate the two leaders | 87.34% | 93.06% |
| D · balance all original counts | 82.02% | 86.11% |

Gemma chose a source winner in 18 of 24 blocks. True scores changed its
choice in six blocks relative to blind selection and seven relative to
rotated scores. Copying a top source method with uniform tie breaking
would achieve 86.75%. Always using A already yielded 87.40%.

**Even a selector given the target results** could reach only 87.58% by
picking the best of the four methods per target, averaged over its laws.
That leaves 0.83 points over blind selection and 0.76 over rotated scores,
below the required two points. This upper bound applies to this menu and
these realized controls. The null result cannot rule out learning from
experience. The experiment tests selection among supplied procedures.
It does not measure invention, social advantage or persistent model change.

Before further model calls, screen a separate development family in
which the best procedure varies with the measurement process. Compare
the best fixed method, the best method per device and a selector using
only a related source. Require room for the planned effect and verify
that source feedback predicts which method wins. Freeze new targets
before testing the selector. Keep the open-world study pending.

## Reproduction

Commit `07562c5` fixed the protocol and runner before inference. A stop
after 505 calls was recovered with the runner's resume option. The saved
prefix was byte-identical. No response was resampled. After inference,
block 26155 had equal totals represented as 0.7999999999999999 and 0.8.
Restoring the common score denominator before comparison corrected one
loss to a tie (sign p .0106 to .0043). All model decisions, raw scores
and screening outcomes stayed the same. The second check enumerates
error positions and integer mistake counts independently of the runner's
answer-path weights for the three main model arms and four procedures.

```sh
uv run python series26.py delayed --replay evidence/delayed26.jsonl | diff - evidence/delayed26.json
uv run python delayed_audit.py | diff - evidence/delayed26-audit.json
```
