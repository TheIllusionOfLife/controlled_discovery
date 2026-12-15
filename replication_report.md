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
