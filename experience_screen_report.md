# How much does past measurement experience buy?

[Design frozen in 3f1d91f](experience_screen_protocol.md) · [Exact planner](experience_screen.py) · [Trees, distributions and decision](evidence/experience_screen.json)

**Eight related devices raised expected accuracy from 83.87% to 87.13%.**
The best possible choice between the two frozen procedures could gain
only 3.91 points. We required four points of room before spending model
calls, so this screen stops here. No LLM was used. The measured mechanism
is learning which instrument to trust from resolved source problems.

## Why the choice changes

Three rapid readings and one reference reading cost the same. A planner
searches every allowed next measurement, considers both possible answers
and picks the final rule with the best expected accuracy. The rapid
planner can adapt within the device. The reference has a 2% error rate.
Here are the expected accuracies of the frozen procedures conditional on
the rapid instrument's actual error rate.

| Family | Rapid error | Three rapid readings | One reference reading |
|---|---:|---:|---:|
| Past devices | 5% | 97.00% | 84.50% |
| Past devices | 40% | 76.00% | 84.50% |
| New device | 5% | 96.06% | 79.50% |
| New device | 40% | 71.68% | 79.50% |

With equal chances of the two regimes and no history, the optimal choice
is rapid, averaging 83.87% across targets. Perfect regime information
lets a selector keep rapid in the first regime and switch to reference
in the second. Its expected gain is half of 79.50 minus 71.68 percentage
points, or 3.91 points, giving 87.78% overall. This bound applies only
to choosing between these frozen trees. A different tree could exploit
regime information during measurement.

## Learning curve

Each previous device supplies a pair of scores on the same law. Pick
the higher cumulative score, splitting ties evenly. The target has a
fresh independent law from a different menu. Related histories share
the target's instrument regime. Independent histories draw a separate
regime for the whole history and have the same marginal distribution.
All expectations integrate over laws, errors and ties.

| Previous devices | Past cost | Related | Independent | Gain over optimal blind |
|---:|---:|---:|---:|---:|
| 1 | 6 | 84.22% | 81.94% | +0.35 points |
| 2 | 12 | 85.34% | 82.03% | +1.47 points |
| 4 | 24 | 86.38% | 82.04% | +2.51 points |
| 8 | 48 | 87.13% | 81.96% | +3.26 points |
| 16 | 96 | 87.55% | 81.81% | +3.67 points |

With eight previous devices, the selector uses rapid measurements
98.6% of the time in the low-error regime and 13.7% in the high-error
regime. Related history beats independent history by 5.18 points.
It clears the two effect checks and the accumulation check. The
instruments exchange rank, but the four-point ceiling check fails.
The independent-history selector can be worse than ignoring history.
All targets cost three units. Previous devices cost extra and require
their performance to be scored.

## How fragile is the gain?

| Rapid error rates | Blind optimum | Selection ceiling | Eight related pairs | Gain over blind |
|---|---:|---:|---:|---:|
| 5% and 40% | 83.87% | 87.78% | 87.13% | +3.26 points |
| 10% and 35% | 83.55% | 85.87% | 84.92% | +1.37 points |
| 15% and 30% | 83.33% | 84.02% | 83.04% | −0.29 points |
| Constant 20% | 84.96% | 84.96% | 83.31% | −1.65 points |

Related and independent histories tie exactly at all five lengths in
the constant regime. In the primary design, switching regimes between
history and target 25% of the time reduces accuracy to 84.54%.
Always switching lowers it to 76.78%. A history can mislead.

## Additional diagnostics after the screen

We kept the original decision fixed and computed two diagnostics.
First, linearly mixing the related and reversed results puts the switch
probability for a two-point advantage at 12.18%. The advantage disappears
at 31.50%. These numbers apply to the primary eight-pair setting.

Second, suppose a known-answer reference sample is available. Count
errors in rapid readings on such samples. Use the known prior and
binomial likelihood to choose the higher expected target score from
the same two procedures. Ten readings reach 87.03%, eleven reach 87.19%
and 48 reach 87.77%. Eleven is the first count to outperform eight
paired devices. This comparison assumes access to calibration labels
and a known noise model. It prices readings only. It is a diagnostic
of a simpler explanation for the gain.

The exercise shows how stable reliability can make prior scores useful
across menus. It cannot demonstrate that a model invented a method,
learned a transferable scientific principle or benefited from a peer.
The projected input triples also recur on the held panel. A stronger
next test would match marginal error rates and vary which probes share
errors. Then test whether experience predicts when to repeat a
measurement or seek independent evidence, against a calibration control
and an optimal history-free planner. Use fresh tasks and freeze a new
screen before any model test.

## Reproduction

```sh
uv run python -m unittest test_experience_screen
uv run python experience_screen.py | diff - evidence/experience_screen.json
```

The planner uses integer likelihoods and the remaining calculations use
rational arithmetic until JSON serialization. A tree is a zero-based row
index followed by the zero and one subtrees. An integer leaf selects a
zero-based rule. Score pairs list rapid then reference. Each case stores
both regimes in the order given by its error rates. The diagnostic
section was added after the initial calculation. All four original cases,
the null check and the decision reproduced unchanged.
