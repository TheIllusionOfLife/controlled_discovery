# Does the next proposal benefit from seeing the retained method?

[Protocol](series26_protocol.md#retention-over-three-and-six-episodes) · [Three-episode scores](evidence/growth26.json) · [Six-episode scores](evidence/longitudinal26.json) · [Exact random control](evidence/search_control26.json)

All streams begin with a common method in each block. The model either
sees the previous best weights (revised) or starts fresh. The selected
stream keeps the winner of the same development contest using the fresh
proposals. This separates the value of showing previous work from the
value of keeping a good result. Accuracy is measured independently on
16 unseen tasks with two probes, averaged within each block.

## Three episodes on 24 blocks

| Stream | First | Second | Third |
|---|---:|---:|---:|
| Fresh, no retention | 79.70% | 78.94% | 78.67% |
| Fresh with selection | 79.70% | 81.13% | 81.53% |
| Revised with selection | 79.70% | 81.36% | 81.50% |

The 120 [recorded calls](evidence/growth26.jsonl) yielded a revised gain
of +1.79 points (paired 95% interval +0.57 to +3.02, sign p = .022).
Both families improved, but the gain fell below the two-point threshold.
The [original E4B result](growth_report.md) on these blocks was +3.07.
The contrast most relevant to revision was −0.04 against fresh proposals
with selection (−1.28 to +1.20). Comparing with fresh proposals without
selection gave +2.83 (+0.70 to +4.96). This latter comparison includes
the advantage of retaining a winner.
