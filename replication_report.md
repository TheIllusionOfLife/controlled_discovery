# Did switching from E4B to 26B rescue peer learning?

**The larger model changed its choices more often. Different peer experience gave no average advantage on the five original blocks.** See the [replication design](replication_protocol.md), [original E4B study](research_report.md) and [26B evidence](evidence/gemma26/).

## From proposed rules to decisions

In development, each proposed instruction competed against the current one on three tasks. Count a change if either of the two selected experiments differed on the same task. The 150 comparisons are repeated observations within five blocks.

| Development outcome | E4B | 26B |
|---|---:|---:|
| First experiment changed | 3/150 | 17/150 |
| Ordered pair changed | 3/150 | 47/150 |
| Set changed, ignoring order | 3/150 | 42/150 |
| Proposals that won / tied / lost on accuracy | 0 / 50 / 0 | 4 / 31 / 15 |

One accepted instruction asked for two groups of equal size. All four promotions occurred in episode two of blocks 103 and 104. Each won by one correct prediction out of 24 on development. The mean proposal across all 50 comparisons scored 2.58 percentage points below the incumbent. A method can change behavior in either direction. Small development panels can also reward chance differences.

## Frozen methods on the same 50 test tasks

| Condition | 26B promotions | 26B accuracy | 26B information (bits) | 26B changed pairs vs initial | E4B accuracy |
|---|---:|---:|---:|---:|---:|
| Initial | — | 71.50% | 1.534 | 0 | 74.75% |
| Private reflection | 1/10 | 71.25% | 1.546 | 4 | 74.75% |
| Peer with memory reset | 1/10 | 72.25% | 1.556 | 6 | 74.75% |
| Same practice tasks | 2/10 | 71.50% | 1.559 | 12 | 74.75% |
| Different practice tasks | 0/10 | 71.50% | 1.534 | 0 | 74.75% |
| Replayed advice | 0/10 | 71.50% | 1.534 | 0 | 74.75% |
| Initial plus raw records | — | 74.50% | 1.709 | 32 | 73.50% |
| Seeded random | — | 80.00% | 1.748 | — | 80.00% |
| Balanced split | — | 78.00% | 1.996 | — | 78.00% |

The [primary contrast](evidence/gemma26/results.json) is the difference in accuracy gains between different and same peer histories. The initial method is common to the pair. Block differences were 0, 0, 0, −2.50 and +2.50 percentage points (mean 0, sample SD 1.77, two-sided exact sign p = 1 with two non-ties). The +2.50 came from a decline in the same-history arm. No different-history revision survived. E4B had five ties. Neither model met the [original follow-up criteria](protocol.md). Five blocks cannot establish equivalence.

All ten pairs of 26B replies differed between history conditions. The two arms chose different sequences on 12 tasks despite the equal average score. Keeping raw records increased accuracy by 3 points over the 26B initial method, with 2.75 points of that mean coming from block 101 alone. This control carries observations into testing, so it cannot demonstrate transfer of a learned method.

## Could 26B execute a supplied rule?

Each menu had one optimal experiment that split the eight hypotheses evenly. The 192 calls cover eight menus with eight presentations and three instructions each. All results below use the original prompts.

| Instruction | E4B optimal | 26B optimal | 26B mean regret (bits) | 26B first displayed |
|---|---:|---:|---:|---:|
| Prediction goal | 8/64 | 2/64 | 0.321 | 10/64 |
| Maximize information gain | 8/64 | 0/64 | 0.326 | 28/64 |
| Count both outcomes and minimize their difference | 8/64 | 12/64 | 0.201 | 44/64 |

The concrete instruction reduced regret by 0.120 bits, clearing the 0.05-bit criterion. Its 18.75% optimal rate fell below the required 50%. E4B chose the first displayed letter 192 times. 26B did so 82 times. Holding letters and output schema fixed, changing only the display changed the 26B answer on 68/96 pairs, including all 32 pairs with concrete instructions. Changing only the schema order changed 0/96. Reduced reliance on the first position still left a strong dependence on presentation.

The [initial attempt](evidence/gemma26/aborted.jsonl) exposed a client compatibility problem. In the restarted run, [19 of 1,500 choice calls](evidence/gemma26/length.jsonl) reached the eight-token cap with a complete, valid JSON letter. Ten were in practice, eight in development and one in testing. None of the calibration choices needed this exception. The model and the acceptance policy both differ from the initial E4B run. The prompts, token limits and evaluator are unchanged.

## Can feedback improve an executable rule?

With 26B proposing arithmetic rules and a fixed interpreter applying them, **private outcome feedback cleared the original exploratory follow-up threshold**. This result comes from the [amended run](replication_protocol.md#procedure-only-amendment-before-transfer-scoring). Each of 12 blocks has its own learned rules and a common panel of 64 transfer tasks. Inference was complete before scoring.

| 26B condition | Valid rules | Information (bits) | Prediction accuracy | Accuracy over all true laws |
|---|---:|---:|---:|---:|
| No rewards | 11/12 | 1.533 | 74.84% | 74.32% |
| Private practice with rewards | 11/12 | 1.722 | 75.29% | 74.83% |
| Advice from matching evidence | 8/12 | 1.537 | 74.67% | 74.12% |
| Advice from complementary evidence | 8/12 | 1.649 | 74.72% | 75.05% |
| First available | — | 1.696 | 76.20% | 75.94% |
| Balanced split | — | 1.988 | 74.22% | 74.43% |

| Paired contrast | Mean bits ± SD | Wins / ties / losses in bits | Exact sign p | Mean accuracy change (points) |
|---|---:|---:|---:|---:|
| Private feedback vs no rewards | +0.189 ± 0.225 | 9 / 1 / 2 | 0.065 | +0.46 |
| Complementary vs matching evidence | +0.112 ± 0.151 | 8 / 3 / 1 | 0.039 | +0.05 |
| Complementary vs private feedback | −0.073 ± 0.268 | 3 / 1 / 8 | 0.227 | −0.57 |

Private feedback met the minimum +0.05 bit, nine-win and positive mean accuracy requirements. [E4B](procedure_report.md#transfer) gained 0.178 bits with seven wins. The difference in cutoff status is weak evidence for a difference between models. For 26B the private accuracy contrast won four blocks, tied two and lost six (sign p = 0.754). First available still outscored every learned condition on accuracy. Averaging over all eight possible true laws per system preserves this finding and adds no independent blocks.

The social hypothesis required gains over **both** matching evidence and pooled private practice. The nominal p = 0.039 for one secondary contrast excludes three ties and is unadjusted for multiple comparisons. It misses the nine-win criterion and the effect reverses against private practice.

### What drove the private gain?

In a post-hoc check we evaluated the ordering of every pair of possible count splits for each total of one through eight surviving laws, including ties. Four rules with rewards (blocks 0, 3, 4 and 11) and zero without rewards matched the balanced-split ordering exactly. For example, the block 11 rule was `x + y - abs(x - y)`. The total is fixed within a choice, so this favors the smallest imbalance. These four blocks account for 0.144 of the 0.189-bit average gain (76%). The decomposition is descriptive and uses groups defined after observing the rules.

The [full transcript](evidence/gemma26/procedures_capped.jsonl) includes seven rules truncated at 160 tokens and three other invalid expressions. All ten received the original first-available fallback. Among the ten private vs blind pairs with both expressions valid, the mean gain was +0.183 bits. Conditioning on validity can introduce bias. The primary analysis keeps all 12 pairs.

**Next test.** Give 26B the [reward controls](discovery_protocol.md) and the accuracy and elimination objectives from [symbolic inquiry](inquiry_protocol.md) on fresh blocks. Use identical menus with correct, shuffled and missing rewards. Include cases where the two objectives require different rankings and give the interpreter target-sensitive features. Measure whether a learned rule switches with the objective and improves unseen predictions. Reward feedback may prompt retrieval of a familiar balanced-split heuristic. The current comparison cannot establish acquisition of an unfamiliar procedure or a peer benefit. Blueprint A remains an open field test.

## Audit trail

The completed runs used 1,640 pilot calls, 192 calibration calls and 96 procedure calls on a local Apple M2 Pro. The two aborted starts are excluded. The [replay summary](evidence/gemma26/summary.json) includes all paired contrasts, validity, per-family outcomes and sensitivity checks. The [reproduction instructions](replication_protocol.md#reproduction) require no model access for audit.
