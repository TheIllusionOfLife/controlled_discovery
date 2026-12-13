# Can a scientist learn a procedure it can apply elsewhere?

Two follow-up studies on 14 December 2026 used the same local Gemma 4 E4B weights as the [original pilot](research_report.md). The first study tests whether a known method changes choices. The second separates proposing a method from computing its consequences. Both are exploratory.

## Calibration

With eight live hypotheses, choosing a probe that divides them evenly yields one bit of information. The earlier easy diagnostic used one mixed column among seven constants. This time every probe had both outcomes, and exactly one had four predictions of each kind.

| Prompt | Optimal choices | Mean shortfall from the best probe |
|---|---:|---:|
| Initial goal | 8/64 | 0.230 bits |
| Maximize information gain | 8/64 | 0.230 bits |
| Count both outcomes and minimize their difference | 8/64 | 0.230 bits |

**The model chose the first displayed option in 192 of 192 presentations.** It chose H or C depending on which came first. Reassigning letters and changing the schema order left that behavior intact. A position-only strategy attains 12.5% by construction. The result failed both [predefined criteria](calibration_protocol.md). The 192 calls cover eight menus and their counterbalanced presentations. This is a finding about the exact short, constrained choice interface used here. Other prompts, models and reasoning budgets may differ.

[Calibration responses](evidence/calibration.jsonl) · [Regret per underlying menu](evidence/calibration.json)

## Transfer

The learner receives practice records for two, four and six candidate laws. Each record gives the number predicting each outcome. When feedback is enabled the record also shows the average number of laws eliminated across possible true laws. The learner emits an arithmetic expression. After all expressions are frozen, the evaluator counts predictions and selects the maximum-scoring probe twice on each new task. For example, a product of the two counts favors balanced splits. This example does not appear in the prompts.

This intervention supplies the counts, an arithmetic language and a reliable executor. It tests whether a model can induce a ranking under that scaffolding. The test uses eight hypotheses and two previously unused families. Quadratic laws combine a pairwise Boolean interaction with parity. Modular laws apply a threshold after modular arithmetic. The learner never sees the family name, target outcomes or test sets. The design measures reuse of a common statistic across families with different underlying rules. It does not measure invention of the hypotheses.

### Results

| Condition | Valid expressions | Information, bits | Accuracy | Quadratic | Modular |
|---|---:|---:|---:|---:|---:|
| No outcome feedback | 10/12 | 1.529 | 74.64% | 75.20% | 74.09% |
| Private practice with feedback | 7/12 | 1.708 | 75.39% | 75.72% | 75.07% |
| Advice from matching evidence | 8/12 | 1.646 | 76.03% | 76.89% | 75.16% |
| Advice from complementary evidence | 9/12 | 1.714 | 74.64% | 74.51% | 74.77% |
| First available | — | 1.696 | 76.20% | 77.02% | 75.39% |
| Balanced split | — | 1.988 | 74.22% | 74.22% | 74.22% |

Each arm had 12 matched trajectories with 64 test tasks apiece. These tasks measure the same frozen rule within a block. There are 12 paired observations for each contrast. A rule tied on all options behaves like the first-available reference. Fourteen of 48 responses were outside the arithmetic language and used that same fallback under the [protocol](procedure_protocol.md). Some contained decimal constants, division or more arguments than the interpreter supports. This failure rate limits interpretation, especially because a rejected rule can outperform a valid one.

| Contrast | Change in bits, mean ± paired SD | Wins / ties / losses | Exact sign p | Accuracy change, points ± paired SD |
|---|---:|---:|---:|---:|
| Private feedback vs no feedback | +0.178 ± 0.265 | 7 / 4 / 1 | 0.070 | +0.75 ± 4.29 |
| Complementary vs matching evidence | +0.069 ± 0.282 | 6 / 2 / 4 | 0.754 | −1.38 ± 2.68 |
| Complementary vs pooled private practice | +0.007 ± 0.208 | 6 / 2 / 4 | 0.754 | −0.75 ± 3.45 |

Wins and sign tests refer to information gain and drop ties for the test. No comparison met the follow-up criteria. The apparent gain from private feedback includes only seven positive blocks against a threshold of nine. Accuracy improved in four, tied in four and fell in four. The experiment gives no reliable evidence of improved prediction or of an advantage from a complementary peer. Some independently produced formulas, including the product of counts, correctly rank balanced splits. This shows the model can express such a rule in the new interface. It leaves open whether the model learned that idea from the feedback or retrieved a familiar heuristic.

### Why information and prediction can come apart

Consider eight candidates described by three independent bits. The outcome we care about depends solely on the third bit. Testing the first two bits yields two full bits of information and leaves predictions at 50%. Testing the third bit settles every target. [The small counterexample](test_sensitivity.py) exercises this distinction. A learner that only sees two counts cannot distinguish which equally sized split matters.

To check dependence on sampled answers, we performed a separate **post-hoc sensitivity analysis**. It holds the rules fixed and averages accuracy over all eight possible true laws in each of the 768 test environments. These additional outcomes create no new independent trajectories.

| Method | Accuracy averaged over every true law |
|---|---:|
| No feedback | 74.48% |
| Private feedback | 74.98% |
| Matching evidence | 75.22% |
| Complementary evidence | 75.07% |
| First available | 75.94% |
| Balanced split | 74.43% |
| Upper bound given the candidates' target predictions | 84.54% |

The upper bound enumerates all first probes and, for each outcome, chooses the best second probe for expected target accuracy. It sees candidate-specific target predictions unavailable to the tested methods, never the identity of the correct candidate. The 8.60 percentage point difference from first-available measures headroom under **additional information and planning**. It does not establish that a learner given only counts can attain the bound. An independent enumeration through the original decoder agreed with the decision-tree calculation for all 72 block-by-method scores.

### Next falsifiable test

Make predicted disagreement on the target cases observable without revealing any answers. Construct paired menus that hold split sizes fixed while changing which hypotheses disagree on the targets. Check whether a learned procedure changes its choice when the targets change. Compare it with first-available, balanced splitting and a target-aware reference under the same observations. Give all conditions identical expression validation and feedback opportunities. Use fresh seeds and accuracy as the primary outcome. Only after establishing transfer should the study scale up the peer comparison.

### Reproduction and limitations

[Recorded responses](evidence/procedures.jsonl) · [Per-rule results and paired deltas](evidence/procedures.json) · [Sensitivity by block](evidence/sensitivity.json) · [Commands](README.md)

The four procedure arms each used 24 local calls. Total usage was 23,051 input and 1,657 output tokens. Calibration used another 33,408 input and 768 output tokens. Direct API fees were zero. Token volume varied with access to evidence. The practice supports are deliberately mirrored and repeated across seeds. A peer here is a separate same-model suggestion call with a different evidence packet. There is no longitudinal teacher development, autonomous dialogue or model-weight update in this study. The results do not warrant an inference about open-world interaction.
