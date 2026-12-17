# Choose between two procedures or decline both

Freeze before inference. [Study 31](matching_report.md) offered one
procedure at a time and defined two names. Here the learner sees two
procedures together and may reject both. We test selection conditional
on availability. Only one procedure came from learning.

## Material

Use the five verified layouts of the same coached prediction formula
and the authored pair counter. Check the archive digest and both
instruments against exhaustive scores. There is no new training. Generate
four new tables per layout with the study 28 generator and indices
`select32-{index}-{attempt}`. A table contains 19 strata, four instruments
and two binary mineral labels. Each table appears with three tasks.

* **Predict** both mineral states by separate majorities within each
  color, averaging over states and strata. The learned formula applies.
* **Separate** a uniformly drawn unordered pair of distinct strata by
  color. The authored counter applies.
* **Decline** both procedures. At even indices predict mineral one alone.
  At odd indices distinguish pairs only among strata with mineral one.
  Score majority accuracy or pair separation on the specified population.

Require at least two positive strata for mineral one. Take the first
table with three distinct unique optima. No model answers enter selection.
This guarantees genuine conflicts and limits generalization. Best minus
uniform instrument choice before inference is 4.54 and 3.38 percentage
points on the two supported goals, 6.58 and 5.86 on the restricted ones.
Report the actual gap to direct choice. If below two points, the supported
utility gate is infeasible for that objective. Do not replace tables.

Use two new Japanese phrasings per goal. Cross wording with the assigned
formula label within layout on supported goals. For restricted tasks
alternate the mapping across layouts, yielding two or three examples per
combination. The descriptions and mappings can give strong clues. A
domain-specific keyword control reads the goal sentence alone, declines
on 鉱物1, selects the counter on 二層 or 組 and otherwise predicts. It
already classifies all eight templates correctly by construction.

## Calls and decisions

Use local Gemma 4 26B with the same digest and Ollama version. Set a
2,048-token window for all conditions to share local model capacity.
Study 31 used 4,096. Check actual lengths. Greedy JSON enums, 12 output
tokens and fresh contexts. Rotate the three display lines through all
positions at fixed seed and fixed enum order. Formula labels 甲 and 乙
swap across tables. 自力 always means direct choice. No feedback, retries
or selection by test results. Allow verified prefix recovery after a
transport failure. Preserve every recorded answer.

1. Name each procedure without a task under three display orders, 30
   calls total. Cache by layout. The glossary defines full prediction,
   unrestricted separation and other.
2. For each of 60 task contexts, obtain one direct instrument choice and
   name the goal in three orders without procedures. Offer both procedures
   and self-selection together in three orders without the glossary.
   These 420 calls bring the total to 450. Only this last condition gives
   the model control over which procedure to execute.
3. Cross the three goal names and the three names of each procedure,
   weighting all 27 combinations equally. Execute on a unique matching
   supported name. Decline for other, no match or collision. Also measure
   matching with supplied correct procedure tags to isolate naming errors.
   The remaining controls are direct, keyword and known compatibility.
   All use the same direct fallback. Invalid responses count as wrong
   decisions and fall back to direct, whose own invalid answer gets
   uniform expected utility.

## Decision

Average within context first. For each policy, report the fraction of
correct use decisions and mean instrument utility separately for all four
goals. Balanced decision accuracy weights prediction, separation and
decline equally, splitting decline evenly across its two tasks. Report
order sensitivity, errors by layout, invalid outputs and token counts.
The 27 combinations and repeated tasks are dependent measurements.

The primary question is whether **free choice** reaches at least 80%
correct decisions on every goal, gains at least two points over direct on
each supported goal and loses at most one on each restricted goal. Apply
the same descriptive checks to supplied matching. Separately flag a
matching advantage at ten points higher balanced decision accuracy than
free choice. Do not infer superior utility from this flag. No significance,
open-world generalization or cumulative learning claim follows.
