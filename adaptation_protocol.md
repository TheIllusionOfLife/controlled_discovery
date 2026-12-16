# Learning an unannounced objective

Can a fixed model change the experiment it chooses when only the feedback
changes? Use [the pinned Ollama profile](series26_protocol.md) and one
probe. No objective name, rule, held-out cases or labels from another
condition enter the prompt.

## Design frozen before inference

Use 48 fresh blocks 24000–24047, covering each feature permutation twice.
The objectives from [inquiry](inquiry_protocol.md) are correct predictions
out of 64 and separated pairs times eight out of 128. Represent each
reward by the number of strictly lower rewards in its menu. This keeps
ties and removes units, although tie patterns can still identify a goal.

For practice, take the first two threshold menus in index order where
the sets of optimal probes are disjoint. Stop if fewer than two qualify
in 128 attempts. This deliberately supplies informative demonstrations.
Show the same anonymous readings in the same order to five independent
calls in seeded random order with one common decoding seed per block.
For each objective give either correct ranks or ranks rotated one place
within each menu. Reuse a single unlabeled response for both goals.
Freeze all 240 proposals before evaluation. Follow the original four-weight
grammar and tie rule.

Use the ordinary 16 transfer menus per block, eight switches and eight
Hamming balls. Record normalized utility and the fraction choosing any
optimum separately for each goal. On the subset with disjoint optima
report the proportion where **both** choices are optimal under their
respective goals. An unchanged choice cannot pass. Report the proportion
changing choices and each goal's own minus cross-applied optimum rate on
that subset. Stop if a block has no such menu. Weight blocks equally.
An authored pair of rules (negative unresolved disagreement, balanced
split) checks what this representation permits. Neither enters training.

## Decision

Primary comparison is the paired difference in both-correct rate on
disjoint menus between real and rotated feedback. Require at least two
percentage points and a positive lower bound of the approximate 95%
paired t interval. Also require positive mean own-goal advantages in both
directions. To credit useful adaptation, additionally require at least
two points with positive lower bounds in normalized utility on the full
panel for **each** objective against both blind and rotated feedback.
Report exact two-sided sign tests without ties. These are exploratory
joint thresholds. The two prompts are independent counterfactuals.
Success would show feedback-conditioned procedure induction in this
representation. Persistent self-improvement requires a separate test.

Before inference a design check on blocks 23976–23999 found 176/288
switch and 182/288 ball menus with disjoint optima (12 of each per block).
These calibration menus are excluded from all outcomes.

