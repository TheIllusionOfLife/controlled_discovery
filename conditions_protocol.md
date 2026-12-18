# Can Gemma extract scope when the vocabulary stays fixed?

[Study 32](selection_report.md) could be solved by checking for a
mineral name. Here the same words appear in every condition. Freeze
this protocol and runner before collecting model responses.

## Paired tasks

Use the pinned five learned layouts and authored pair counter. For each
layout generate two new 19-stratum tables from the previous generator.
Use the first seed `conditions33-{style}-{n}` starting at zero with at
least two positive strata for mineral one, unique optima for all four
objectives, and neither saved rule optimal for either restricted task.
The two restricted optima may coincide. No model answers enter selection.

Each table has eight instructions, a full crossing of three binary fields.

| Field | First value | Second value |
|---|---|---|
| Metric | Prediction accuracy | Pair separation |
| Prediction target | Both minerals | Mineral one only |
| Pair population | All strata | Strata containing mineral one |

Only the metric and its relevant field determine compatibility. Use the
learned method for both minerals, the authored counter for all pairs and
the direct answer for either restriction. Include both the selected and
excluded phrase on each line. One style puts the selected phrase first,
the other puts it last. Keep the table and the multiset of characters
and phrases fixed within each eight-way comparison. Each style has five
tables. Wording and table are coupled across styles. Reverse the formula
labels across styles, alternating the starting mapping by layout.

Best minus uniform instrument choice before inference is 5.46, 2.25,
8.16 and 7.09 points for both minerals, all pairs, one mineral and
restricted pairs respectively. Report the available gains over actual
direct choices. If an applicable goal offers less than two points, mark
its utility threshold infeasible. Never redraw a table.

## Interventions

Use the study 32 Gemma 4 26B model digest and Ollama runtime, local
independent prompts, greedy JSON enums, a 2,048-token window and at most
12 generated tokens. Share the seed across display orders for each probe.
Check actual lengths. No feedback or redraw. After infrastructure failure
resume by validating all completed requests into a fresh transcript.

For each of 80 contexts collect 13 calls, 1,040 in total.

* Ask once for a direct instrument without tools.
* Free choice sees both formulas, input mappings and a direct option.
  Rotate all three display lines at fixed labels and enum order.
* Flat classification uses the three objective labels from study 32,
  including other. Rotate all three definitions and supply the correct
  procedure purposes to the program.
* Field extraction asks separately which value was selected for each
  field. Show the entire task and table each time, with both orders of
  the two candidate answers. Combine all eight order assignments. The
  program applies the known compatibility rule to extracted fields.
  It ignores the irrelevant field, including invalid answers there.

Only free choice gives the model the final invocation decision. The two
classification policies both have supplied mappings. A missing required
answer is incorrect and falls back to direct. Invalid direct choices
score the uniform expectation. Compare against the unchanged keyword
rule, an explicit parser for the adoption marker, direct choice and
known compatibility. The keyword rule always declines and the parser
always routes correctly by construction. The parser shows how much a
template-specific algorithm can achieve.

## Analysis and decision

Average over orders within context. Weight the four objectives equally
for primary use accuracy, including explicit rejection on restrictions.
Also report the study 32 weighting that gives decline one third in total.
Report paired utility by goal, extraction accuracy by field, display
sensitivity and per-layout results. Track invalid answers and tokens.

Compare pairs differing in one bit at fixed table and answer order.
For changes requiring a different route, count both decisions correct
and separately any change in action. When the relevant restriction is
toggled there are 20 pairs per metric. When the irrelevant setting is
toggled there are also 20 per metric. Check action stability there.
Changing the metric yields 40 pairs, ten of which require declining on
both sides. Keep those separate from the other 30. Count invalid answers
as failures for joint correctness and stability. Order combinations and
shared tables are dependent observations.

The primary contrast requires extraction to beat both flat classification
and free choice by at least ten percentage points on four-goal accuracy.
Separately, require 80% correct use on each goal, a gain of two points
over direct on each supported goal and at most one point lost on each
restriction, as in study 32. Report both decisions even if they diverge.
These are descriptive thresholds. Extraction uses additional calls and
an explicit decomposition. No claims about efficiency, open language,
new learning or independent social transfer follow.
