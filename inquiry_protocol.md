# Can an investigator learn faster by choosing what to observe?

## Intervention

In the [previous study](aggregate_report.md), an incorrect program could fit all 32 practice rewards. One extra measurement distinguished it from the intended rule. Here the investigator chooses only four distinct measurements from 32 available options. We test whether selecting options where the remaining programs disagree improves transfer under that constraint.

Use the previous 15,744 programs, anonymous four-column observations and four practice menus. Keep each block's column permutation, curriculum, candidate tie order, unlabeled pool and test systems identical across arms and objectives. Start each trajectory from scratch. A learner receives one scalar feedback value per chosen probe, without the goal name, true law, held-out data or unselected rewards. The simulation computes each program's prediction on every unlabeled option for all arms. No language model or external service is used.

## Hidden objectives

Each block runs three separate worlds. Each concerns the value of a probe that divides eight possible laws into two groups. More reward is always preferable.

- **Accuracy.** Count correct majority predictions across all targets and possible true laws after observing the probe. This reproduces the previous objective.
- **Conflict.** Negate the number of unordered pairs of laws that still agree on the probe but disagree on a target, summed over targets. This penalizes unresolved predictive disagreement.
- **Elimination.** Count the number of unordered pairs separated by the probe, multiplied by eight. This favors balanced splits independent of target predictions. The factor reflects eight targets and lets the existing grammar represent the score exactly.

All three deterministic objectives are expressible in the supplied grammar. For each selected query discard every program that predicted a different value. Deploy the first survivor in one seeded random order, fixed within block. Stop with an error if none survives. Keep measuring through four observations even if a rule is uniquely identified earlier.

## Comparisons

- **Active.** For each unqueried option, partition surviving programs by their predicted answer. Minimize the sum of squared group sizes. Under a uniform prior on survivors this minimizes the expected number left after the next answer. Recompute after each measurement.
- **Planned.** Before any answer, greedily minimize the same criterion using the joint predicted answers for the entire prefix over the initial program set. Both designs start with the same option and seeded tie order. Planned queries never respond to labels.
- **Random.** Sample four options uniformly without replacement. Average 16 independently seeded trajectories within each block and objective. Each trajectory sees four labels. The learner cannot combine them.
- **Fixed.** Use the first four options in the first practice menu.

Each trajectory has the same 503,808 initial program–option predictions and four observed answers. The cost of ranking queries differs. Survival counts refer to programs, some of which can make equivalent predictions. The uniform weighting of programs is a design choice. The actual three objectives do not follow this prior.

## Calibration and analysis

Calibration used 24 separate blocks (1896–1919) with switch and Hamming-ball test systems. Average optimal probe selection was 76.48% for active, 73.59% for random, 71.40% for fixed and 77.52% for planned. After calibration we added a secondary diagnostic of the first step with exactly one surviving program. Assign five if multiple programs remain after four. This is a capped score, not an observed fifth query.

Freeze this protocol and all main trajectories before generating their test panels. Use 48 fresh blocks (1920–1967) with all 24 column permutations represented twice. Each block has eight new one-of-three and eight new binary inner-product systems as in the previous study. Each frozen checkpoint chooses the highest predicted reward among eight probes, breaking ties by first position. Credit any actual optimum. No test feedback reaches the learner.

The primary endpoint is the fraction of held-out systems on which the investigator chooses an optimal probe, averaged equally over the first four checkpoints and the three objectives. This measures speed of transfer across a small observation budget. It differs from target-bit accuracy. Compare active minus random using block-paired differences. Require at least two percentage points with a positive lower paired 95% t endpoint against both random and fixed for evidence of useful experiment selection. Require the same criterion against planned separately to attribute additional value to adapting the sequence to observed answers.

Report checkpoint curves, per-objective contrasts, final performance, full recovery of all eight reward values, the fraction with one survivor, and normalized regret (shortfall from the best available utility divided by the range, zero on all ties). For the accuracy objective also measure the original two-probe prediction accuracy over all eight possible true laws. Use the 48 blocks as independent units. Report two-sided exact sign tests dropping ties. Secondary comparisons are exploratory without multiplicity adjustment. No claims about neural learning or an investigator inventing the acquisition criterion.
