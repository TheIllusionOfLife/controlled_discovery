# When does a transferred method help choose the next experiment?

Freeze before inference. The [previous joint task](composition_report.md)
always used intersection and the peer and solo histories always coincided.
Here the response law varies. A model proposes a shortlist, chooses a
measurement, sees the result and chooses another. A deterministic executor
removes contradicted rules. Only the resulting program is deployed.

## What is learned

Use all 24 fresh blocks 26016–26039, one per permutation of instrument
roles, and the [pinned 26B settings](series26_protocol.md). Use greedy
program decoding as in [acquisition](specialties_protocol.md). Each
learner gets **one** four-lab packet per specialty to limit redundant
evidence. We do not condition inclusion on prior mistakes or successful
specialization. In each block learn one switch rule from the first packet.
Use the second packet for recurrence, with three matched histories.

- Exchange uses an independent session with no initial rule.
- Private sees the initial switch rule and learns from the same outcomes.
- Shuffled uses an independent session with rotated recurrence outcomes.
  It controls feedback quality, not independence.

Match the second packet, sampling seed and rule enumeration. Reuse the
first rule across arms. Track whether private and independent methods
actually differ. If inputs coincide, identical subsequent decisions
provide no evidence about a benefit of their origin.

## Joint systems and budget

Predict the binary response of a single device. Four sensors report
whether their readings changed. The true inputs are responsiveness to
an intervention (change on its sensor) and recurrence (no change on its
clock sensor). The other bits are irrelevant. In three separate worlds
per block the final circuit fires on both inputs, at least one, or exactly
one. No world name enters a prompt. This changes the previous lowest-index
device task. Results are comparable within this new experiment.

Split all 16 four-bit vectors by bit-sum parity. Use one seeded parity
for eight available measurements and the opposite parity for eight
unseen inputs. Shuffle the pool and keep it fixed within block. Every pair
of sensor states is balanced on both sides. This engineered extrapolation
can make different functions observationally identical on the pool.

The interpreter offers the two learned tests and their AND, OR and XOR.
Retain even redundant options when tests collide. Randomize display IDs
and decoding order within block. Gemma proposes an ordered shortlist of
three distinct IDs before any joint results. The interpreter calculates
each hypothesis's predictions on the eight options. For two rounds
Gemma picks one unused row from the displayed prediction table, with
the first measurement and surviving hypotheses visible in round two.
Keep only hypotheses consistent with all revealed results. If all are
contradicted, record exhaustion and compare the minimum-error rules.
Always spend two distinct queries. Freeze the first best-fitting program
in original proposal order, without test-time feedback or further calls.
Store every measured answer, shortlist, decision, elimination and program.

All three arms have five logical model calls per world, including the
two acquisitions, one proposal and two experiment choices. Share the
acquisitions and shortlist across worlds. Use the same seed and grammar
for corresponding decisions. Cache identical requests within a block,
recording logical references. No information from another world enters
a query. Freeze every trajectory before constructing held-out evaluations.

## Controls and decisions

Primary endpoint is exact binary prediction accuracy averaged over the
eight unseen inputs and three laws within each block. Report all 24
paired differences, approximate 95% t intervals and two-sided exact sign
tests ignoring ties. Separate the following exploratory claims.

1. Transfer requires at least 75% exchange accuracy, and at least five
   points with positive lower bounds over both its first untested proposal
   and the shuffled arm.
2. Credit experiment selection only with the same five-point margin and
   positive lower bound over the exact mean for all 56 ordered random
   pairs on the same shortlist and tie order.
3. Credit social benefit only with transfer and the same five-point and
   interval criteria against matched private practice.

As mechanism checks, compare deterministic greedy splitting on all five
offered rules, the 80 unrestricted single and two-sensor forms, and the
three true-component binary combinations. At each step minimize the sum
of squared outcome counts among minimum-error hypotheses, breaking query
ties by pool order. Average tied final rules uniformly. Each comparison
gets two answers but uses different computations and priors. In particular
the last is a positive control with privileged knowledge. Track correct
components, coverage of the true function, exhaustion and recovery.
