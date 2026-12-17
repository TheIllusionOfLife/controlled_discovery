# Can whole-experiment feedback reveal the useful grouping?

[Protocol](aggregate_protocol.md) · [Calibration](evidence/aggregate_calibration.json) · [Main scores and programs](evidence/aggregate.json) · [Follow-up audit](evidence/ambiguity.json)

**Symbolic search recovered the intended grouping in 47 of 48 blocks.** The learned programs reached 83.37% accuracy on unfamiliar systems. Supplying the correct grouping and reduction in advance gave 83.56%. The two methods chose identical programs in 47 blocks.

The [previous study](representation_report.md) supplied a partition of the observations and a correct value for every part. Here the learner saw four anonymous columns and one reward per experiment. It had to choose which field to count, how to group the records, what formula to apply and how to combine group scores. No language model was involved.

## How experience changed the result

The learner tested all 15,744 programs on two practice probes. At each stage it discarded the half with the largest cumulative errors and doubled the observations available to the survivors. We recorded the leading rule after each stage. Only after freezing all stages did we evaluate them on the same held-out panels.

| Practice rewards | Candidates evaluated at stage | Held-out accuracy | Unique exact fit in full class¹ |
|---:|---:|---:|---:|
| 2 | 15,744 | 80.48% | 24 / 48 |
| 4 | 7,872 | 81.40% | 29 / 48 |
| 8 | 3,936 | 81.77% | 31 / 48 |
| 16 | 1,968 | 83.14% | 46 / 48 |
| 32 | 984 | 83.37% | 47 / 48 |

¹ A supplementary audit counted every program consistent with every observation so far, independently of the learner's pruning. Every checkpoint winner fit its observed rewards perfectly. Additional observations ruled out alternatives that had fit earlier evidence equally well. The 2.89-point gain from two to 32 rewards reflects both more evidence and more computation.

## Transfer and controls

Practice used threshold, interval and circuit systems. Each of 48 new blocks contained eight test systems based on exactly one of three signed bits being true and eight based on binary inner products. The score averages target accuracy over two adaptive probes and all eight possible true laws. Both test families differ from the previous study, so compare absolute accuracy within this study.

| Method | Accuracy | One of three | Inner product | Structure | Exact | Pairs |
|---|---:|---:|---:|---:|---:|---:|
| Learned | 83.37% | 84.50% | 82.24% | 47 | 47 | 47 |
| Random subset, all 32 rewards | 77.81% | 78.84% | 76.79% | 17 | 13 | 18 |
| Full class, six rewards | 81.55% | 82.71% | 80.39% | 38 | 38 | 39 |
| Scrambled rewards | 76.38% | 77.08% | 75.69% | 14 | 6 | 9 |
| At most one grouping field | 76.14% | 76.86% | 75.42% | 0 | 0 | 0 |
| Correct grouping supplied | 83.56% | 84.65% | 82.46% | 48 | 48 | 48 |
| First checkpoint | 80.48% | 81.67% | 79.30% | 34 | 31 | 32 |

The last three columns count blocks out of 48. Structure checks the counted field, grouping keys and reduction. Exact requires correct prediction of all 128 first-probe rewards in the block. Pairs requires correctly ordering a separate pair where the older four features tie despite different rewards.

| Learned minus comparison | Difference in points | Paired 95% interval | Wins / ties / losses | Sign p |
|---|---:|---:|---:|---:|
| Random subset (primary) | +5.56 | +4.45 to +6.66 | 34 / 14 / 0 | <0.001 |
| Full class, six rewards | +1.82 | +0.69 to +2.95 | 9 / 39 / 0 | 0.004 |
| Scrambled rewards | +6.99 | +5.99 to +7.98 | 42 / 6 / 0 | <0.001 |
| At most one grouping field | +7.23 | +6.75 to +7.71 | 47 / 0 / 1 | <0.001 |
| Correct grouping supplied | −0.19 | −0.56 to +0.19 | 0 / 47 / 1 | 1.000 |
| First checkpoint | +2.89 | +1.64 to +4.14 | 16 / 32 / 0 | <0.001 |

The prespecified structure recovery criterion passed. The primary comparison, full-class control and scrambled control each used 94,464 program–probe predictions per block. The random subset sampled 2,952 programs and included the known correct rule in 13 blocks. Full initial coverage accounts for much of the advantage over that baseline. The 1.82-point gain over full coverage with six examples missed the separate two-point criterion for adaptive allocation. Supplying the correct grouping used only 5,248 predictions. Joint search came close at 18 times that cost.

Intervals use paired t estimates across blocks. Exact two-sided sign tests omit ties. Secondary contrasts have no multiplicity correction. Caching makes prediction counts different from physical compute costs.

## Why one block failed

In the intended program, group by target identity and possible probe outcome. Within each group, count how many laws predict target zero (x) and how many laws are present (y). The formula `max(y-x,x)` counts correct majority predictions. Adding these values gives the whole-experiment reward.

In block 1864 the selected program reversed the roles of probe bit and target bit. It still used the right arithmetic. Exactly two programs fit the first two observations. **All 30 further observations left that tie intact.** Seeded order favored the reversed rule. It scored 75.20% on the held-out panel.

After the experiment, we examined unused practice menus in curriculum order. The first menu left the tie intact. On the first probe of the second menu the intended rule predicted 42 and the reversed rule predicted 38. The observed reward was 42. This extra diagnostic never changed a reported score. A single retrospective case cannot establish a general benefit from actively choosing observations.

## Interpretation and next test

The learner found a transferable representation within a finite language that already contained the solution. The researcher still chose the anonymous table, count operations, expression grammar, possible reductions and reward function. The 48 blocks test different instances and column permutations of the same underlying objective. No claim about language model improvement or general intelligence follows.

The next test should vary the hidden objective and give each learner the same small observation budget. Compare choosing probes where surviving programs disagree with random and fixed-order sampling. Measure the decline in consistent alternatives and accuracy on new systems. This tests whether the learner can acquire more useful experience by deciding what to investigate.

## Reproduction

Use the [pinned offline environment](README.md#reproduce). The first two commands refit the programs from scratch. The last recomputes the follow-up audit independently of the selected programs.

```sh
uv run python aggregate.py --calibrate | diff - evidence/aggregate_calibration.json
uv run python aggregate.py | diff - evidence/aggregate.json
uv run python ambiguity.py | diff - evidence/ambiguity.json
```

A separate verification checked 192 distinct practice systems and 768 distinct evaluation systems with no shared law tables. It reproduced all 336 arm scores and 240 checkpoint scores through the original sequential decoder. The checkpoint scores overlap the arm scores. All comparisons use 48 paired blocks.
