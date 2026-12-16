# Can feedback change which question a scientist asks?

[Protocol](adaptation_protocol.md) · [240 recorded requests](evidence/adaptation26.jsonl) · [Rules, scores and contrasts](evidence/adaptation26.json)

**The model sometimes picked the right question for each hidden goal.**
One goal rewards predicting unseen answers. The other rewards dividing
candidate explanations as evenly as possible. In 482 of 768 new menus
the two goals had no optimal question in common. On these, a fixed choice
must fail at least once. The model saw identical practice readings and
instructions in independent calls. Only the ranks shown as rewards varied.

| Feedback | Changed question | Both choices optimal | Prediction accuracy | Split utility |
|---|---:|---:|---:|---:|
| Correct | 54.66% | 18.23% | 72.71% | 94.56% |
| Rotated | 57.56% | 6.07% | 71.00% | 89.94% |
| Hidden | 0% | 0% | 72.29% | 89.56% |
| Analyst rules | 70.07% | 44.13% | 74.57% | 99.59% |

The first two columns use disjoint menus only. There were 6–14 per block.
The two utility columns use all menus. Each of the 48 blocks receives
equal weight. Raw both-correct counts were 95 with correct ranks and 33
with rotated ranks. The blind row shares one rule by design. Analyst rules
use the same features with a known objective. They check capacity.

## Decisions

The primary advantage for getting both choices right was **+12.16 points**
(approximate paired 95% interval +4.46 to +19.85, sign p = .00053).
The policy trained for prediction selected an optimal prediction probe
10.97 points more often than the policy trained for balanced splits on
disjoint menus. The reverse comparison for optimal splits was +18.40
points. The directional adaptation criterion passed. Simply changing
choices was even more common under rotated feedback.

| Correct minus control, points | Estimate | Paired 95% interval | Sign p |
|---|---:|---:|---:|
| Prediction vs hidden | +0.43 | −0.66 to +1.51 | .511 |
| Prediction vs rotated | +1.72 | +0.67 to +2.76 | .029 |
| Split vs hidden | +5.00 | +1.70 to +8.31 | .034 |
| Split vs rotated | +4.62 | +1.39 to +7.86 | .108 |

**The full utility criterion failed.** Neither prediction gain reached
two points. Gains from correctly ranking split rewards were larger.
The sign test and mean interval give different signals for split utility
against rotated feedback. A few large gains can lift the average.

This is evidence for goal-dependent selection within the supplied feature
space. Feedback could cue a familiar heuristic through its tie pattern.
Only especially informative examples were used for practice. Independent
calls do not demonstrate memory, persistent improvement or an explicit
internal representation of the goal. This one-probe accuracy should be
compared within this study, separately from the earlier two-probe results.

## Replay

```sh
uv run python series26.py adaptation --replay evidence/adaptation26.jsonl | diff - evidence/adaptation26.json
```

For a fresh local run use the pinned [26B settings](series26_protocol.md)
and supply a new path without `--replay`.
