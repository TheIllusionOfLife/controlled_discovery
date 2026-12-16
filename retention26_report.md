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

## Six episodes on 48 separate blocks

The 528 [calls](evidence/longitudinal26.jsonl) cover two passes through
the three practice families on fresh cases. All scores below use the same
held-out panel within each block. The three-episode trial above uses
different blocks, so the two curves cannot be joined.

| Method | 1 | 2 | 3 | 4 | 5 | 6 |
|---|---:|---:|---:|---:|---:|---:|
| Revised with selection | 78.56% | 79.52% | 80.51% | 81.34% | 81.68% | 81.92% |
| Fresh with selection | 78.56% | 80.76% | 81.77% | 82.05% | 82.38% | 82.63% |
| Random with selection | 78.56% | 79.70% | 80.86% | 81.40% | 81.96% | 82.30% |
| Fresh, before selection | 78.56% | 79.51% | 79.08% | 79.07% | 79.22% | 79.87% |
| Revised, before selection | 78.56% | 79.53% | 80.10% | 80.90% | 80.99% | 81.12% |

| Paired change in points | Estimate | Approximate 95% interval | Sign p |
|---|---:|---:|---:|
| Revised, 3 to 6 (primary) | +1.42 | +0.39 to +2.45 | .092 |
| Revised, 1 to 3 | +1.95 | +1.05 to +2.85 | <.001 |
| Revised, 1 to 6 | +3.37 | +2.18 to +4.56 | <.001 |
| Final revised vs fresh with selection | −0.71 | −1.79 to +0.37 | .383 |
| Final revised vs random with selection | −0.37 | −1.44 to +0.69 | .864 |
| Revised vs fresh proposals before selection, episodes 4–6 | +1.62 | +0.69 to +2.55 | .002 |

Both families improved over each half. Neither half reached the two-point
criterion and revision failed to outperform either selected control.
There is evidence for a gain over six episodes, with substantial gains
also available through validation of unguided candidates.

## What limits progress?

Averaged over all 2,401 possible four-weight vectors at each of five
draws after the common start, random proposal plus selection reaches
**82.05%**. The exact calculation groups equivalent directions and
propagates their probabilities through the validation decisions. Revised
finished 0.12 points below this expectation (−0.97 to +0.72). Selected
fresh proposals finished 0.58 points above (+0.02 to +1.15, sign p = .059).
This small secondary contrast is sensitive to the choice of statistic.

Showing the incumbent improved individual late proposals. It also produced
only 2.48 distinct ranking directions per six proposals on average, versus
3.58 for fresh proposals and 5.52 for random ones. These are algebraic
directions, and some can make identical choices on particular menus.
Less exploration is a possible explanation for the missing final advantage.
The experiment did not randomize diversity itself.

## Replay

```sh
uv run python series26.py growth --replay evidence/growth26.jsonl | diff - evidence/growth26.json
uv run python series26.py longitudinal --replay evidence/longitudinal26.jsonl | diff - evidence/longitudinal26.json
uv run python -c 'import json, search_control; print(json.dumps(search_control.analyze(json.load(open("evidence/longitudinal26.json"))), indent=2))' | diff - evidence/search_control26.json
```
