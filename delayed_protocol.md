# Can a researcher recover from an early mistake?

Freeze before inference. The [two-query study](active_report.md) found
that many correct rules disappeared at proposal time. Here we test
retention, tolerance of unreliable feedback, experimental design and
reuse of a measurement procedure separately. There is no peer contrast.

## Sampling and separation

Use the [pinned local 26B profile](series26_protocol.md) and greedy
enumerated decoding. Use every target block 26136–26159 once. Match
each to source 52271 minus target, spanning 26112–26135 in reverse.
Each panel covers all 24 permutations of the four channels. No role
retains its sensor within a pair. Both panels share the task family.

For each device use the independent trained condition of the
[previous protocol](active_protocol.md). Acquire two single tests
from separate four-lab packets. Build both literals and their AND, OR
and XOR. Ask for the top three on a permuted display, then append the
remaining two in display order. Preserve all slots, including duplicates.
Within each block share this order and the eight pool rows across arms.
Use all three hidden operators with equal weight. Test a single selected
rule on all eight opposite-parity vectors with true labels. All target
model decisions precede any target test scoring. No model sees a hidden
operator or held-out target label.

## Interventions

* Five uses all slots. Three uses the first three. Both start with
  equal probability per slot and multiply matching weights by nine
  after each answer. Common scale factors do not affect the odds.
  Permanently eliminate a slot once its weight is at most 1/81 of
  the leader's. This requires at least two measurements. Normalize
  stored masses by their sum to recover the truncated probabilities.
* Hard uses five slots and removes every inconsistent survivor on
  the first conflict. Ignore an observation if it would empty the set.
  This contrast changes the weighting and stopping rule together.
* In these three arms Gemma sees predictions, current relative weights
  and previous observations. It chooses an unused experiment three
  times. Use the highest final mass, breaking ties in proposal order.
  Share identical requests within a block at matched step seeds.
  Different weights or slots can change the subsequent queries.
* Random uses the five-slot update over all 336 ordered triples of
  distinct pool rows. Also report the two-query prefix of Five and
  a fresh run of the previous three-slot prompt with two queries and
  minimum-error readout. These are descriptive budget checks.
* Expand the entire binary decision tree before scoring. Primary
  measurements flip independently with probability 0.1. Sum all
  answer paths with probability 9^(depth-errors) / 10^depth using
  the queried row at each node. Secondary clean scoring follows the
  true path of the same policies, including the noise-aware prompts.

## Reusing experience

On the source evaluate four fixed methods using the five-slot update
and the same three-measurement budget. Balance probability mass,
balance survivor counts, split the two highest-ranked survivors,
or balance all original counts. Minimize absolute vote imbalance,
breaking ties by pool order. With fewer than two survivors the
top-pair method takes the first available row.

Before target acquisition, Gemma picks one method from descriptions
with true source noisy mean accuracies (memory), scores cyclically
reassigned in display order (rotated), or no scores (blind). Match
display order and seed. Only the chosen ID controls the target
procedure. Compare with the exact uniform average too. Source
feedback uses development labels across all three laws and all paths.
This is privileged experience for choosing a supplied procedure.
It cannot establish invention or weight learning. The direct model
and the fixed procedures are distinct decision makers.

## Decision rule

Average held accuracy across laws within each target. Use paired
differences across 24 targets, approximate two-sided 95% t intervals
and descriptive two-sided sign tests excluding ties. For each primary
contrast require a gain of at least two percentage points and a
strictly positive lower bound. Retention compares Five to Three,
delay compares Five to Hard, active choice compares Five to Random.
Carry requires memory to beat blind, rotated and uniform separately.
These are exploratory screening decisions without multiplicity
adjustment. A full mechanism claim would require all four and
independent replication beyond this fixed family. Clean scores and
individual laws are diagnostics only.
