# Can a learner infer a grouping and scoring rule from whole experiments?

This protocol follows the [local reward study](representation_report.md). The earlier setup provided the correct partition and a reward for every component. Here the learner receives one anonymous table and one integer reward per candidate probe. The task is to infer a program that maps a table to its reward. The experiment uses deterministic symbolic search with no model calls.

## Information boundary

An observable row describes one candidate law and one prediction target. Its four fields are a law index, a target index, that law's predicted probe bit and its predicted target bit. Each block permutes the columns, with all 24 permutations used twice in the main study. Tables are sorted lexicographically. A field has no name in the learner. Values and cardinalities remain visible. The input contains all candidates' predictions, never the identity of the true law.

Use the first four menus of the earlier balanced [curriculum](longitudinal_protocol.md), one fresh system per menu. Each has eight laws, eight targets and eight probe options. Each practice label is the total number of correct majority predictions after that probe, summed across the eight possible true laws and eight targets. No group membership, component payoff or evaluation score is supplied as supervision.

## Program class and fit

Pick one field to count. Group rows by any subset of the other three fields, including none. For each nonempty group let x count zero values in the chosen field and let y count all rows. Apply one arithmetic expression to each group and reduce the results by sum, minimum or maximum. This is a deliberately limited language. The investigator supplies the table design, count operations, possible groupings, arithmetic primitives and reductions.

Collapse the [3,532 expressions](representation_protocol.md) by exact equality for every 0 ≤ x ≤ y ≤ 64, keeping the shortest then lexically first representative. The resulting 164 functions, four fields, eight grouping choices and three reductions give 15,744 programs. Seed the candidate order separately in each block. Use absolute error summed over observed probe rewards.

| Arm | Candidate allocation | Program–probe predictions |
|---|---|---:|
| Learned | Successive halving. Evaluate all programs on two probes. Retain the lower-error half, double the evidence, and repeat through 32 probes. Reuse earlier losses. Stable sorting preserves prior order on ties. | 94,464 |
| Random | Uniformly sample 2,952 distinct programs from the same seeded permutation and score each on all 32 probes. | 94,464 |
| Broad | Score all 15,744 programs on only the first six probes. | 94,464 |
| Scrambled | Use the learned procedure after rotating the labels by one within each eight-probe menu. | 94,464 |
| Restricted | Fit every program with at most one grouping field to all 32 probes. | 251,904 |
| Fixed | Supply the counted field, grouping by target and probe outcome, and summation from the previous study. Fit the 164 expressions on whole rewards. | 5,248 |
| Early | Use the first checkpoint of the learned procedure. | 31,488 |

These are logical prediction budgets. Caching and sorting affect actual runtime. Broad search controls for covering the full class. The restricted and fixed comparisons diagnose the importance of joint grouping and the value of knowing the correct structure. They have different costs. Save each winning program, practice rewards, losses, layouts and both search trajectories. All inputs can be regenerated from block identifiers.

## Calibration and transfer

Blocks 1800–1823 used switch and Hamming-ball panels. The learned approach scored 85.32% versus 79.62% for random and 78.82% for scrambled. After seeing the initial calibration, we added the broad control (84.30%) and retained the calibration blocks. We replaced two proposed evaluation generators resembling the practice families before using any main blocks. The main evaluation is frozen before running blocks 1824–1871.

Generate held-out panels only after all 48 blocks' rules are frozen. Each panel contains eight systems of each of two new kinds. One tests whether exactly one of three signed bits is true. The other computes the binary inner product of two pairs of signed bits. Each law may be complemented. Inputs are permuted and candidate laws must have distinct probe and target halves. Use the same two adaptive probes as before, highest predicted score with first-on-tie behavior, and the original majority decoder. Average prediction accuracy over all eight possible true laws, then across tasks within a block. Evaluate all five frozen checkpoints on the same panel. No test outcome influences a proposal.

## Criteria

The primary contrast is learned minus random. For evidence of useful structure recovery, require at least two percentage points with a positive lower paired 95% t endpoint against random, scrambled and restricted, and positive mean gains in both families against each. Also require each of these checks to pass in at least 24 blocks.

1. Recover the correct counted field, grouping and sum.
2. Predict every first-probe reward exactly on the 16 held-out tasks (128 values).
3. Strictly order the first unequal-reward probe pair that ties under the older four features, scanning up to 256 separate tasks per block from index 1000.

Report fixed, early and broad comparisons separately. Apply the same two-point and interval threshold against broad before attributing a meaningful benefit to adaptive allocation beyond full initial coverage. Use blocks as paired units. Report two-sided exact sign tests omitting ties. Secondary comparisons are exploratory without multiplicity correction. Success is limited to finding a representation in the supplied language for a fixed reward function. It cannot establish open-ended scientific discovery, general intelligence development or social learning.
