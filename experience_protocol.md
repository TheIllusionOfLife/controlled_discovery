# Does memory improve the next proposal?

Protocol frozen before inference for the experience accumulation study. This is a paired intervention on what the scientist can recall when it makes its sixth proposal. It isolates access to a common history. It does not estimate what would happen if different memory systems had generated different histories from the start.

## Exposure and intervention

Use 48 fresh blocks, 1536–1583, with the six-episode [longitudinal design](longitudinal_protocol.md). Balance feature assignments and practice order. Generate exactly one five-episode trajectory per block using the fixed local Gemma 4 E4B, retained weights, and strict promotion on fresh development problems. Record every proposal, the incumbent and candidate validation scores, and which method survived. All branches share these events.

Before episode six, a separate model call writes a short explanation of the successes and failures using just the five proposal records. It sees no new examples or test results. The episode-six model gets 16 current examples in all conditions. Randomize condition order and pair the sampling seed. All conditions use a fresh context. The four weights produced by each call are frozen as given. **No final selection, rejection or retry** precedes the test. No example crosses a block. Abort on unusable responses. Measure actual token usage because histories differ in length and explanation costs an additional call.

| Condition | Additional information available to the final proposer |
|---|---|
| A · None | No history |
| B · Retained | The incumbent weights, as in the preceding study |
| C · Outcomes | All previous proposed weights, development scores, and retained weights |
| D · Observations | All 80 earlier observations with their verified rewards |
| E · Explanation | Only the explanation produced from the records in C |
| F · Ranker | A statistical rule fitted to all 96 observations, evaluated directly without a final model call |
| Scrambled | Same as D with past rewards rotated by one position inside each eight-probe menu. The current packet remains intact. |
| Hybrid | Current observations plus the rule fitted by F, which the model may revise |

Use the [prior scoring interface](discovery_protocol.md). For F, assign one vote for each correctly ordered pair of unequal rewards within a menu, minus one for a reversal, zero for a prediction tie. Never compare rewards across menus. Choose the highest total among the 97 ranking directions, one legal representative per direction with seeded tie breaking. Retain the retrospective ranker's use of the known algebraic equivalence between weight vectors. No outcome from development or test informs this fit. Also score a ranker fitted only on current examples. Compare one, three and six packets to check the prior exploratory learning curve. The ranker has an engineered objective and searches its finite class exhaustively. It is a strong baseline, not a compute-matched model call.

## Decisions

Freeze all 48 blocks before generating held-out switch and Hamming-ball tasks. Apply each proposed method in isolation to 16 new tasks per block with two adaptive probes. Average target accuracy uniformly across all eight possible true laws. Use blocks as the independent units and report paired differences, approximate paired 95% t intervals and exact sign tests dropping ties. Report family means and the frequency of algebraically constant rankings.

Primary comparison is D minus A. Require at least two percentage points and a positive lower interval endpoint against both A and scrambled to attribute a meaningful gain to correctly remembered observations. Secondary comparisons include B, C and E versus A, E versus C, D versus B, F versus D, F versus current-only fit, hybrid versus F, and F at six versus one packet. Apply the same threshold to the last three comparisons as exploratory diagnostics of accumulation and model-added value. Record the fraction of hybrid decisions that repeat F's direction. No multiplicity adjustment or general claims about intelligence. Earlier results have already informed this design.
