# Can an agent induce a more informative feature?

## Intervention

The old four readings aggregate counts of pairs of candidate laws. Two probes can have the same readings yet yield different prediction accuracy. Here the evaluator supplies finer measurements. The agent can invent a nonlinear function of those measurements. We supply the decomposition, the arithmetic language and the rule for combining results. The agent never receives the meaning of the readings, the aggregation breakdown of a test case or a suggested expression.

A group contains the candidate laws predicting a particular probe outcome. For each of eight prediction targets inside a group, count the laws predicting zero and the total number of laws. Assign those readings to x and y in alternating order by block. A rule maps x and y to an integer. The executor sums across both possible outcome groups, including empty ones, and all eight targets. Select the highest scoring probe with first-on-tie behavior. After observing the true outcome, apply the same procedure to the surviving laws and remaining probes. Use the original fixed majority decoder.

For practice, construct every pair with group size 1–5 and zero count from zero through group size. The local reward is the number of correct predictions when the majority bit is used and each law is true once. The 20 rows are shuffled by block. In the scrambled condition rotate rewards to the next zero count within each size, wrapping at the end. In the blind condition omit rewards. Keep row order and inference seed paired and randomize condition order. Make one independent local Gemma 4 E4B call per condition per block with the same free-text budget as a reflection. Use the existing bounded arithmetic parser. Keep invalid expressions as first-available policies. No repair or selection. Abort on an incomplete inference.

## Controls and calibration

Enumerate 3,532 symbolic expressions from x, y, 0, 1, abs, min, max, addition, subtraction and multiplication with at most two operations. Minimize the sum of absolute errors, resolving ties by expression length then lexical order. Compare fits to the first three shuffled examples, all 20 examples and all 20 with scrambled rewards. Include the first-available policy and the [earlier linear ranker](experience_protocol.md) trained on its usual 96 observations. Its input, supervision and search space differ. It provides context only.

On 24 calibration blocks (1704–1727) the symbolic learner with correct records reached 85.18%, versus 78.38% from three rows, 75.16% from rotated labels and 78.05% choosing the first probe. The older ranker reached 83.23%. This design has room for a two-point gain against uninformative policies. Freeze the following analysis before inference.

## Decision

Use 48 fresh paired blocks, 1728–1775. Freeze all proposals before generating any held-out panels. Use 16 new switch and Hamming-ball tasks per block. Score two adaptive probes and average target accuracy over every possible true law. The primary comparison is the model with verified rewards minus the blind model. Require at least two percentage points with a positive lower paired 95% t endpoint against both blind and scrambled, positive gains in each family against each, and correct strict ordering on at least 24 of 48 feature collisions. Use exact two-sided sign tests excluding ties and report secondary comparisons without multiplicity adjustment.

For each collision, scan up to 256 separate tasks from index 1000, then probe pairs in lexicographic order. Take the first pair with identical old readings and different one-probe rewards. Count a tie or reversal as a failure. Also check exact local reward extrapolation on all 25 inputs with group sizes 0, 6, 7 and 8. Record validity and raw responses. These diagnostics are separate from prediction accuracy.

The unit is a block with a fresh evaluation panel, practice ordering and sampling seed. The 20-row table is fixed up to ordering and sensor assignment. Results cannot establish discovery across different underlying scientific laws of local reward. The symbolic learner is a positive control. Require a passing model result before proceeding to a test of social transfer of model-induced features.
