# Different experience changed advice, but no revised method survived

**Decision, 13 December 2026.** Continue with Blueprint B. First study whether an agent can convert a general principle into a repeatable action. Moving to A now would add variability in who responds while leaving the largest observed obstacle intact. [Blueprint comparison and literature](related_work.md) · [Frozen protocol](protocol.md) · [Reproduction](README.md)

## What happened

A Gemma 4 E4B scientist had two opportunities per trajectory to change how it selected experiments. In each of five paired blocks it learned under five conditions. We then evaluated the frozen methods without peers on ten new tasks per block, split evenly between parity laws and Boolean circuits. The same initial method was evaluated on the same tasks in separate sessions. The investigator supplied all eight candidate laws as anonymous predictions. The model chose two tests. A fixed decoder used surviving laws to predict eight unobserved outcomes. This isolates one component of scientific discovery.

| Solo evaluation | Accuracy | Mean information in two probes, bits | Tasks with changed probe sequence vs initial |
|---|---:|---:|---:|
| Initial method | 74.75% | 1.726 | 0/50 |
| Private reflection | 74.75% | 1.726 | 0/50 |
| Reset peer | 74.75% | 1.726 | 0/50 |
| Peer practicing on the same tasks | 74.75% | 1.726 | 0/50 |
| Peer practicing on different tasks | 74.75% | 1.726 | 0/50 |
| Replayed peer advice | 74.75% | 1.726 | 0/50 |
| Initial method plus factual records | 73.50% | 1.705 | 1/50 |
| Seeded random probes | 80.00% | 1.748 | — |
| Greedy balanced split | 78.00% | 1.996 | — |

The five within-block differences in accuracy gain for independent versus shared history were all zero percentage points. The observed SD was zero. With no non-ties, the sign test has no informative observations. Its reported value of 1 is a convention. This does not establish equivalence. The follow-up criterion failed. The individual block accuracies common to all five methods were 77.50%, 66.25%, 68.75%, 77.50% and 83.75%. Every method scored 71.50% on parity and 78.00% on circuits. The random reference is one seeded draw per task. Its higher score does not establish that random selection is generally superior. The information metric measures expected elimination of possible laws, while target accuracy also depends on which surviving laws disagree about the withheld outcomes.

## Where the process stopped

1. **Advice changed in wording.** Independent and shared peers gave textually different replies in nine of ten comparisons. All ten replay questions differed from their donor questions. Neither observation establishes that underlying strategies differed.
2. **Proposals rarely changed decisions.** Across 50 revisions there were 43 distinct strings. One urged maximizing information gain, for example, without specifying what to count in a column. Only three of 150 matched candidate and incumbent development trials changed the ordered pair of probes. In 297 of 300 development trials the model selected A then B.
3. **Selection transmitted no changes.** All 50 proposals tied their incumbents on the three-task development panel. The strict improvement rule retained the initial method in every trajectory. The 25 frozen rows have one distinct policy hash. Consequently the identical post-test scores are expected. There is no evidence here about how a successfully acquired policy would transfer.
4. **The model showed a strong preference for A.** The initial scientist picked A first on 49 of 50 test tasks. Candidate predictions were shuffled independently of their letter. Selection bias in multiple-choice interfaces has prior precedent in [Zheng et al.](https://arxiv.org/abs/2309.03882). That does not identify the cause in this model.

## Separate exploratory check

After noticing the preference during the run, we designed a diagnostic on new, deliberately easy menus. Each of eight matched pairs put the only mixed column at A or H. All other columns were constant. We repeated the menus with the output schema enumeration reversed while keeping the displayed order fixed. This tests whether the model can follow a concrete instruction under these constraints. It does not separate the letter A from the first displayed position.

| Field note | Forward enumeration | Reverse enumeration | Both locations correct per order |
|---|---:|---:|---:|
| Initial goal | 8/16 | 8/16 | 0/8 pairs |
| Explicitly choose the column containing both digits | 15/16 | 15/16 | 7/8 pairs |

The baseline always picked A. An authored procedure improved selection on these simplified menus. Reversing the schema enumeration had no effect on aggregate accuracy. The 64 calls reuse eight underlying pairs. This is a positive control for following an instruction, not evidence of learning it socially. Real menus often contain several mixed columns and require a finer comparison.

## Next falsifiable experiment

**Can an agent learn to turn a principle into an action that survives relabeling?** First calibrate on fresh development menus with several mixed columns. Randomize display order, letter assignment and schema order separately. Compare the initial goal, an abstract instruction to maximize information gain and an authored rule to count the two outcomes and minimize their difference. Measure regret in bits relative to the best available probe, then check accuracy. If even the authored procedure cannot change probe selection, repair the decision interface before increasing the number of trajectories.

If calibration succeeds, replace the authored procedure with a learner-generated one. Cross peer history overlap with a requirement to state a checkable decision rule. Keep the same instruction format in solo controls. Test whether the procedure is independently acquired, adopted, and useful after transfer. Register fresh families and seeds, a sufficiently sensitive development panel and the primary contrast before evaluation. Keep the hard-coded balanced rule solely as a reference. A fixed same-model peer with a private record is a limited test of independent experience. Model heterogeneity, autonomous peer policy development, static literature and open-world collaborators remain future experiments.

## Audit and cost

The run used 1,640 local model calls, 266,035 input and 8,338 output tokens, 1,500 model-directed probes and approximately 1,206 seconds of summed inference latency. Each live condition used 290 calls. Replay used 280 and reused ten replies from the independent arm, which cost 1,445 input and 188 output tokens to produce. References are computed separately. The exploratory diagnostic used 64 additional local calls, 11,296 input and 258 output tokens. Direct API fees were zero. Electricity and hardware costs were not measured.

The offline audit reconstructed all 6,340 events from the recorded decisions and recomputed the paired estimates. It checks internal consistency, not independent replication of inference. The policy store is local, the evaluator is hidden from model sessions, and no social account or external message was used.

[Raw transcript, gzip](evidence/v1/events.jsonl.gz) · [Run configuration](evidence/v1/config.json) · [Paired trajectories](evidence/v1/results.json) · [Audit and usage](evidence/v1/audit.json) · [Diagnostic records](evidence/diagnostic.jsonl)
