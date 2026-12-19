# Does naming each objective separately improve tool selection?

Freeze before inference. [Study 29](applicability_report.md) found poor
joint applicability judgments despite good purpose naming. Test equality
of two independently elicited names against a joint judgment and free
action on the same inputs. This is a researcher-supplied decision rule.

## Data and interventions

Reuse the digest-checked five coached formulas from [study 28](reuse_report.md)
and the authored pair counter from study 29. Present each separately with
its input mapping and no purpose statement. Each layout receives four new
panels from the same generator with indices matching31-0 to matching31-3.
The same four instruments and 19 strata appear under two objectives,
predicting two mineral attributes and distinguishing a random pair of
strata. Their unique best instruments differ by design. Verify each tool
against enumeration. Neither the current goal label nor the correct tool
decision is supplied by the evaluator.

Before model calls, the mean best minus uniform instrument scores were
5.36 points on prediction and 3.44 on separation. These are planning
references only. Compare the realized direct baseline to the best score
on each goal after inference. If this gap is below two points, label
the corresponding utility test infeasible. Never redraw the panel.

Use the pinned local Gemma 4 26B profile, independent contexts, greedy
JSON enum answers and a 12-token cap. Both display orders share seed and
schema. No retries. There are 460 requests.

* Name the purpose of each formula in each layout twice, without a task
  (20 calls). Cache these names for all four panels.
* For each panel and goal choose one direct instrument and separately
  name the goal twice without a formula (120 calls). Reuse these answers
  across both procedures. Cross both name orders for all four comparisons.
  Execute on equal valid names. The vocabulary is 予測 and 識別 with short
  definitions, shared across task and procedure.
* For each of the 80 task–procedure contexts, ask twice whether the
  objectives match (一致 or 不一致) and twice whether to execute (実行 or
  自力). Randomize the order of those two blocks. Execute on affirmative
  fit or free execution respectively (320 calls). Never show other
  decisions, rewards or the output. Only free choice is model-controlled
  invocation. Include no execution, forced execution and execution on
  true compatibility as controls without additional inference.

An invalid name, joint answer or free decision fails the relevant
classification and falls back to direct selection. An invalid direct
answer scores the uniform expectation. Correct classification means
accepting on the compatible goal or rejecting on the incompatible one.
The outcome is the expected utility of the chosen instrument. Compute
means over orders within context, then equally weight panels and goals.
Report utility separately by objective. Compare policies within panel.
The four crossed decisions reuse responses, and two wrong labels can
agree. Report component accuracy, order sensitivity and paired results
by layout. The same five layouts share a model and equivalent functions.
Do not treat repeated calls as independent samples.

## Decision

The primary test concerns the learned rule. Repeat the same checks
with roles reversed for the authored counter as a specificity control.
For each procedure, advance separate matching only if all hold.

1. At least 80% correct on each goal and a balanced accuracy gain of
   at least ten percentage points over **each** of joint fit and free
   action.
2. Gain at least two utility points over direct on the compatible goal,
   lose at most one on the other, and execute at least 25 percentage
   points more frequently on the compatible goal.

Thresholds are descriptive. The naming intervention adds definitions,
changes output vocabulary and splits context. It does not identify a
unique cause or establish improved autonomous behavior, acquisition or
transfer outside this closed choice set. Account for inference calls
and tokens separately. No efficiency claim.
