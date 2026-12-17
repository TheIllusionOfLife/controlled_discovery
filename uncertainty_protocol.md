# Can an investigator recover after a misleading observation?

## Design

Use the [active inquiry task](inquiry_protocol.md) and its 15,744 symbolic programs. Each block has 32 eligible measurements across four practice systems, with four distinct queries per trajectory. Repeat the comparison for three hidden goals that reward accurate predictions, reduced target disagreement or elimination of candidate laws. Keep the anonymous column order, starting class, seeded tie order, unlabeled measurement tables and test panels paired within block. Each trajectory starts fresh. A learner receives only the scalar answer to each chosen query. The goal, clean answers and errors are reserved for evaluation.

Use identical additive error sequences by observation number across arms within a block and objective. Policies may ask different questions. Only comparisons on the same planned or random sequence isolate the update rule.

| Condition | Observation errors |
|---|---|
| Clean | All four measurements are correct. |
| Noise (primary) | Independent integer errors with probability 0.75 of zero. A nonzero error has a fair sign and magnitude starting at one, increasing by one with probability 1/7 at each draw until the first stop. |
| Shock | A fair +1 or −1 on the first measurement followed by three correct measurements. |
| Stress | The same errors as the primary condition multiplied by eight, preserving their signs and timing. |

Do not clip impossible values or disclose the condition to the learner. A unit of error has different importance across the three reward scales. Elimination rewards in particular are multiples of eight.

## How explanations change

- **Elimination.** Keep only hypotheses that fit each observation exactly. A conflict with every remaining hypothesis previously aborted the run. Here log it, ignore that observation and preserve the last nonempty set. No discarded program returns.
- **Voting.** Reconsider every program each time. Deploy the one predicting the most answers exactly. The size of a discrepancy does not matter.
- **Likelihood weighting.** Start with equal prior weights. Under the primary error model an error of d has probability 0.75 × 7 raised to the power −|d|. A program's posterior weight is proportional to 7 raised to the negative sum of absolute errors. Deploy the maximum-weight rule, equivalently the minimum absolute error rule. Keep the full integer loss for every candidate across all observations. Use the same model even when the errors are larger.

All ties use a common seeded order. For active query scoring and displayed posterior confidence only, ignore weights more than 16 loss units behind the leader. Their combined omitted mass is at most 15,744 / 7^17 relative to the leading weight. This approximation never removes a candidate from later updates or winner selection.

## How questions are chosen

Apply all three methods to the same four [preplanned queries](inquiry_protocol.md#comparisons). Also compare elimination and likelihood weighting under active inquiry and under a single shared uniform random sequence without replacement per block. For active inquiry, group the weight of current explanations by their predicted clean answer for each unobserved option. Minimize the sum of squared group weights. Elimination gives each survivor unit weight. Active inquiry uses a disagreement heuristic. It does not integrate the noise channel into a look-ahead calculation. Match the observation budget. Computation differs.

## Calibration and decision

On separate switch and Hamming-ball calibration blocks 1992–2015, likelihood weighting with preplanned queries reached 99.05% optimal choices after four noisy observations versus 72.48% for elimination and 87.76% for voting. This leaves little room for active inquiry to improve the final result. After seeing calibration we added the stress condition and a secondary comparison averaging all four checkpoints. The original calibration results were checked unchanged.

Freeze the main analysis before running blocks 2016–2063. Complete all practice trajectories before generating the 16 evaluation systems in each block. Use eight new one-of-three systems and eight binary inner-product systems as before. No feedback from a held-out system reaches a learner.

- **Primary.** After four noisy observations, compare likelihood weighting minus elimination on the same planned queries. Use the fraction of held-out systems on which the chosen probe maximizes the true utility, including ties. Average equally across objectives within block.
- **Recovery.** In the shock condition count a recovery only if the first deployed rule failed to predict all 128 clean rewards on the held-out panel, the fourth predicts every one exactly and the fourth rule disagrees with the first reported observation. Divide by all block–objective runs. Compare the same two planned arms. An elimination learner can recover if it ignored the first report as impossible. Otherwise it cannot contradict that report. Also show voting as a reversible control.
- **Active inquiry.** Compare final noisy likelihood-weighted active performance against both planned and random with the same update. Report average optimal-choice rates over all checkpoints separately.
- **Secondary.** Report the voting comparison, contradictions, clean and stress results, final regret, per-objective choice rates and the original two-probe target-bit accuracy under the accuracy objective. One-step optimality and final prediction accuracy are different endpoints.

Require a gain of at least two percentage points with a positive lower endpoint of the approximate paired 95% t interval for each decision. Both active comparisons must pass to support an active advantage. The 48 blocks are the paired units. Use exact two-sided sign tests excluding ties. Secondary comparisons have no multiplicity adjustment. Interpret results within this supplied rule class and noise model.
