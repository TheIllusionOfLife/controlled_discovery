# Can the value of measurement experience be detected?

Freeze this development screen before computing the results. The
[previous study](delayed_report.md) allowed less than one percentage
point of improvement over its blind selector. Here we vary a physical
property that can persist across tasks, the error rate of a rapid
instrument. Is a history of outcomes useful even against the strongest
history-free planner in this experiment?

## Devices and constraints

Use four binary inputs. Supply a menu of five rules. In the source
family the rules are x, y, AND(x,y), OR(x,y), XOR(x,y). On target
devices they are x, y, z, odd parity of x,y,z and majority of x,y,z.
The last input is irrelevant. Evaluate the two families separately.
Sample a fresh uniform hidden rule independently on every device. All
eight even-parity inputs are available for measurements. Predict on all
eight odd-parity inputs. Each half contains each triple x,y,z once, so
the simulator stores the eight projected rows in lexicographic order.
This tests transfer of a measurement choice to a changed rule menu.
Within a device the split measures generalization to a changed nuisance
bit. It does not test extrapolation to unseen relevant input values.

Each device permits three cost units. A rapid binary reading costs one.
A reference reading costs three and flips with probability 2%. No row
can be repeated within a procedure. The two options therefore exhaust
the useful budget, with three adaptive rapid measurements or one
reference measurement. Ignoring extra readings is allowed. Conditional
on the regime and law, errors are independent. With equal prior
probability the rapid instrument flips 5% or 40% of readings. Hold the
regime fixed through a history. These deliberately separated rates and
costs are design assumptions. They are not estimates of real sensors.

## Strong history-free baseline

For each family and instrument solve the finite decision problem by
backward induction over unused rows, observed bits and the joint hidden
law and regime. At a leaf deploy the offered rule maximizing expected
correct held predictions. For each first measurement sum optimal values
of the two branches. Break ties in row and rule order. Freeze the two
resulting trees per family. A history-free planner knows the menus,
prior and error rates. It may infer the regime from its own observations.
Compare with the better of its two initial instrument choices. The
cost constraint and exhaustive search make this the optimum under the
stated information, action and prediction restrictions.

The selection ceiling averages the better fixed tree score in each
regime. It is an upper bound for selecting between these two trees.
An agent allowed to redesign a tree after learning the regime could
do better. No agent sees a target label before selection.

## Source experience and decision criteria

For each past device run both frozen source procedures in independent
sessions on the same hidden law. Charge six units per pair. Reveal
only each procedure's number correct out of eight after resolution.
For 1, 2, 4, 8 and 16 pairs choose the procedure with higher total
source accuracy, splitting ties evenly. Carry only that choice to
the new target. Compute the full distribution of score differences,
then convolve it across independent devices conditional on regime.
Enumerate outcomes exactly. No simulated seed, model call or sampling
interval is needed. Histories cost extra even when the target budget
is matched.

Compare with an equally long history from an independent regime,
a history from the opposite regime and a 25% probability of regime
switch. Repeat the complete planning and scoring under 10% versus 35%,
15% versus 30% and a constant 20% rapid error rate. These are stress
tests of the design, with the priors supplied anew to all planners.

Advance the primary design to a separate model experiment only if
different procedures win strictly across regimes, the selection ceiling
exceeds the blind optimum by at least four points, and eight related
pairs beat both the blind optimum and independent history by at least
two points. Eight pairs must also outperform one. Require the constant
regime control to show zero related versus independent gain. Report
all cases regardless of success. These are design checks, not evidence
of model learning. Reserve fresh histories for any model test.
