# Can the learner use a method that it can describe?

Freeze before inference. The [previous study](coaching_report.md)
found an output-format effect on supplied sums. Test whether it carries
over to experiment choice, then repeat the dialogue. Keep the exposure
procedure unchanged, including its imperfect numeric forecasts, so that
the intervention here is the evaluation interface.

## Sequence

1. Use the archived final coached rule from cycles01 on 12 fresh
   calibration menus (stream modecal01). Independently rotate the four
   test rows by one and repeat the enum and free choices, comparing
   selected underlying tests after undoing the rotation. Report both
   rather than using calibration to tune prompts.
2. On stream learn27, run the frozen [three-round procedure](coaching_protocol.md)
   with new menus, the active Codex session and the local pinned 26B
   learner. Save the initial, final private, final live and last-round
   reset strategies. No evaluation results reach the learner.
3. Compare all four saved methods on 24 new menus (stream modeeval01).
   Within each panel split evenly between eight candidates with one
   target and twelve with two. Shuffle call order within a case. Use
   shared seeds for a given case. Separate calibration and main results.

## Modes and controls

* Enum and free receive identical direct-choice prompts, greedy decoding
  and a 384-token cap. Only enum sets a JSON string enumeration. Require
  one letter after trimming and decoding the enum when applicable.
* Table asks for the four predicted counts before the selected letter
  in one call with the same cap. Score a valid final selection even if
  the table is malformed. Report complete bounded tables, exact cells
  and consistency with the highest listed count separately.
* Python asks for one arithmetic score expression per saved method and
  variable layout before generating menus. Supply the four contingency
  counts (positive/negative test crossed with target present/absent)
  per target. Use four cyclic name assignments and their reversals.
  Allow only a small arithmetic subset, including min, max and abs.
  Evaluate in a restricted interpreter. Sum the values over targets,
  choose a maximum and average ties uniformly. Average all eight
  layouts. Include a no-method expression control with the same goal,
  features and operators. This supplies grouping and exact arithmetic.
  It is a different system with different compute costs.

All modes use one fixed stream of responses. No retries for malformed
outputs. A non-stop termination or invalid selection or program receives
the expected score of uniform selection on that case. Report completion
and fallback separately. Generate every program before any test cases.
Fresh calls use pinned local inference and no network tools for Gemma.

## Decision

Report mode-specific expected accuracy, optimal choice rate and valid
outputs. For each mode require at least two percentage points over
both initial and private for a descriptive coaching signal. Separately
require two points over reset for evidence of accumulated benefit.
For Python also require two points over the no-method control before
crediting the stored policy. Compare enum and free choices on identical
cases, including failures. One trajectory, multiple modes, and small
menus preclude population claims. Rows, variable layouts and cases
are repeated observations. Keep all results including negative ones.

## Calibration-triggered sensitivity check

Calibration produced no valid whole-response program for the previous
coached rule. Some completed responses included a stand-alone formula
at the end. Before starting modeeval01, specify one additional parser.
Take only the last nonempty line of each normally completed response,
without stripping code fences, explanations or assignments. Keep the
same restricted interpreter, comparison, ties and fallback. Apply this
once to both panels, including the no-method control. No retries or
selection based on scores. The original whole-response rule remains
primary. Count exact hit formulas on all 620 nonnegative integer
contingency tuples of total eight or twelve as an additional diagnostic.
This stronger property is not required for a ranking to be correct.

## Exploratory correction after the main panel

Four of the eight live rules wrapped a scalar sum in an unsupported
sum call. Keep all primary and last-line results frozen. Check each
original rule for a normal termination, short single expression and
executability on one synthetic input with cell counts 1, 2, 3, 4.
Retain executable rules unchanged. For each failure run one neutral
retry and one diagnostic retry, with matched seeds, original prompt
and previous completed answer if available. Disclose only the type of
execution error. Never supply a score, corrected expression or case.
Use the strict parser. After both variants are frozen, compare them
and the original on 24 new menus (stream repair01). Include all arms
and the no-method control. Check full count equality on the original
620 tuples. This follow-up is motivated by these specific failures.
It cannot establish a general advantage for diagnostic feedback.
