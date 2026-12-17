# Does performance keep improving after three episodes?

Frozen before inference, 14 December 2026. This study reuses the [growth design](growth_protocol.md) and the [same four anonymous features](discovery_protocol.md) with new trajectories and a validation-only search control. No peer or external service participates. Model weights remain fixed.

## Design

Use 48 paired blocks, IDs 1440–1487. Balance the six practice orders eight times and the 24 channel permutations twice. Visit threshold, interval and logic-circuit practice once in the assigned order, then repeat the order on new cases. Each episode has two menus with observed outcomes and eight separate development tasks. Reject duplicate training or development laws across tasks by checking whole ordered task tables. In the second pass only the cases change. One proposal is shared in episode one. For episodes two through six randomize the order of two local calls within each block and episode. Match sampling seeds, model digest, task exposure and decoding budgets.

| Stream | New proposal after the common start | What is retained |
|---|---|---|
| Fresh | Local model, current observations only | Latest proposal, no selection |
| Selected | Same fresh proposal | Winner against its incumbent |
| Revised | Local model, current observations plus retained weights | Winner against its incumbent |
| Random | Four independent uniform integers in the same range, seeded per block and step | Winner against its incumbent |

Every selection uses identical development cases and two-probe accuracy averaged over all possible true laws. Keep the incumbent on ties. The random control has the same number of proposals and selection opportunities, requires no inference after the common start and sees no examples. It measures what unguided search plus external validation can achieve. Do not reroll unhelpful or equivalent proposals. Record and score unselected revision proposals too.

Freeze all checkpoints before generating new held-out panels. Score each procedure without further model calls on 16 unseen environments per block, half switches and half Hamming balls, averaged over all eight possible true laws. Share the same panel across arms and episodes within a block. All 48 blocks count equally. Outcomes within blocks are repeated measurements. Save every model request, proposal, promotion and test score. Abort on invalid responses. No interim use of test data.

## Decisions

Primary endpoint is paired change in revised accuracy from episode three to six. A gain counts as continued improvement if it reaches two percentage points, the approximate paired 95% t interval has a positive lower endpoint and both family means improve. Apply the same rule separately to episodes one to three to evaluate replication of the prior early gain.

Require the final revised procedure to beat both selected and random by two points with positive lower endpoints before crediting an advantage to revision. Compare final revised with fresh, final selected with random, and mean pre-selection proposal accuracy in episodes four to six with fresh as secondary diagnostics. Report effect sizes, intervals, exact two-sided sign tests dropping ties, trajectories and promotion counts. Interpret the comparisons as exploratory without multiplicity adjustment. A missed threshold does not establish equivalence or a permanent plateau. A positive result describes a bounded system with external evaluation.
