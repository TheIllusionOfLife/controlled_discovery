# Does repeated feedback lead to better independent decisions?

[Design](coaching_protocol.md) · [Six Codex replies](evidence/coaching26/coach.jsonl) · [407 Gemma calls](evidence/coaching26/gemma.jsonl) · [Methods and choices](evidence/coaching26/result.json) · [Independent score audit](evidence/coaching26/audit.json)

**Gemma wrote a correct general procedure but did not reliably apply it.**
Across 24 fresh problems, the last coached method scored 67.53%, down
1.39 points from the original and up 0.17 points over matched private
practice. Neither the coaching nor the accumulation criterion passed.

## What changed during the conversation?

In each round Gemma selected an experiment, received verified hit
counts, formulated a question, applied an updated strategy to another
case and forecast all four tests' hit counts. Both learners received
the same cases and correct counts. Codex answered only the live
learner's question and then reviewed its attempt. One short strategy
survived each update. All provisional and final updates passed the
format filter. The [previous comparison](dialogue_report.md) had
included an entire incorrect example in one retained strategy.

| Round | Question in brief | Forecasts A, B, C, D | Verified counts |
|---|---|---|---|
| 1 | What does a positive reading change? | 8, 8, 1, 1 | 6, 7, 6, 6 |
| 2 | Which group is the majority? | 12, 12, 12, 12 | 9, 10, 7, 8 |
| 3 | Should the groups receive different weights? | 24, 24, 24, 24 | 14, 14, 15, 17 |

The coached learner requested verification on all three exercises.
Private practice and the reset also always selected CHECK. None of the
28 practice forecasts was exact. With no confident responses or fully
correct attempts we cannot establish confidence calibration.

The final live method, translated from Japanese, said to count presence
and absence of each target separately in the positive and negative
groups, sum the larger count in every group and choose the largest
total. This specifies the scoring rule. A literal implementation of
the rule can achieve the menu optimum. The model itself selected just
10 of 24 optimal tests when shown that instruction.

## Independent choices after freezing

All checkpoints used the same 24 unseen problems. Each cell is expected
prediction accuracy given the chosen test, averaging all equally likely
true faults. Each half contains twelve cases. The model only chooses
the experiment. A fixed majority-vote procedure makes the predictions.

| Stored strategy | One target | Two targets | Overall | Optimal choices |
|---|---:|---:|---:|---:|
| Initial | 69.79% | 68.06% | 68.92% | 12 |
| Coached 1 | 68.75% | 64.93% | 66.84% | 9 |
| Coached 2 | 69.79% | 67.71% | 68.75% | 12 |
| Coached 3 | 68.75% | 66.32% | 67.53% | 10 |
| Private 1 | 67.71% | 65.97% | 66.84% | 9 |
| Private 2 | 68.75% | 67.01% | 67.88% | 11 |
| Private 3 | 68.75% | 65.97% | 67.36% | 9 |
| Reset before round 3 | 68.75% | 66.67% | 67.71% | 10 |

Coaching changed eight choices versus the initial strategy. Two
improved, four worsened and the remaining changes preserved the score.
The final coached learner beat its first round by 0.69 points and
trailed reset by 0.17 points. Reset received the same two messages in
round three, which can themselves contain earlier insights. Uniform
selection averages 65.49%. Optimal selection averages 75.35%.

## Can the model execute the method?

On the prespecified 12-case subset we also asked separately for each
test's number of correct predictions. Each method therefore has 48
integer forecasts. Picking the highest forecast costs four calls.
The direct choice takes one. The final column averages uniformly over
ties instead of taking the first maximum.

| Method | Exact counts | Below majority floor | Direct accuracy | First maximum | Uniform ties |
|---|---:|---:|---:|---:|---:|
| Initial | 3/48 | 16 | 68.75% | 64.24% | 65.02% |
| Private 3 | 3/48 | 17 | 67.71% | 61.46% | 62.76% |
| Coached 3 | 2/48 | 21 | 67.71% | 65.63% | 63.92% |

A predictor can always ignore the test and predict the overall majority
for each target. Splitting the population and taking the majority in
each group cannot lower this accuracy. After coaching, 21 forecasts
fell below that floor. Four menus received identical forecasts for all
four tests. Direct selection agreed with a unique predicted maximum
on just one menu. These are separate model calls. We cannot infer
which calculations Gemma performed internally during direct choice.

## The output constraint affected the arithmetic measurement

These checks were added after observing the low count accuracy.
[Count hints](evidence/coaching26/count.json) and [matched output controls](evidence/coaching26/formats.json)
use the final coached rule on the same 48 target counts. Neither check
changed the learner. All tests retained the menu, method, greedy decoding,
seed, 32-token limit and disabled thinking. In the constrained condition
Ollama received a JSON schema enumerating string representations of the
allowed integers. Free output was scored strictly as a single integer
with optional surrounding whitespace and normal termination.

| Information given | Exact under enum | Exact under free text | Invalid free responses |
|---|---:|---:|---:|
| Original count prompt | 2/48 | 0/48 | 48 |
| Explicit procedure | 1/48 | — | — |
| Counts in each group | 0/48 | — | — |
| Addition inline | 0/48 | 1/48 | 36 |
| Same terms on a separate equation line | 1/48 | 46/48 | 0 |
| Correct integer to copy | 48/48 | — | — |

In 47 of the 48 inline additions the enum answer was the first
addend. The first case ended with `3+3整数のみ。`. Gemma emitted
`"3"` under the schema and `3+3=6` without it. The latter missed the
integer-only requirement. We then separated the arithmetic from the
surrounding prose with line breaks and wrote `3 + 3 = ?`. Under this
layout the model returned `6` without the schema and `"3"` with it.

Across all 48 delimited equations, the only body field differing
within each pair was the output format. All responses in both settings
ended normally. The unconstrained version got 24 of 24 two-term sums
and 22 of 24 four-term sums correct. All 48 original free responses
hit the token cap. The inline free responses included 32 cap hits and
four completed non-integer outputs. All counted as errors.

The numeric forecast instrument is sensitive to both rendering and
constrained generation in this configuration. The experiment gives no
basis for claiming that Gemma generally cannot add. The supplied sums
already contain the correct majority counts. Success on them does not
show that Gemma can construct those counts or choose the best test.
The direct choices used letter enums, whose sensitivity remains open.
Retain the negative coaching result for this implementation. Before
increasing the number of lessons, calibrate independent count extraction
and letter selection on fresh development menus, including permuted
answer labels and unconstrained output with enough room to finish.

## Scope and reconstruction

One trajectory, six replies from the active Codex session, and 791
local Gemma calls across three stages. All stored text is from these AI
exchanges. No private human record was used. Repeated cases do not
supply independent learners. Coach compute and elapsed time are not
matched. This runner can resume a stopped conversation. A new stream
still needs a responding coach at six points. There is no scheduled
service or autonomous Codex process.

Run from the project root. The four offline checks require no server.

```sh
uv run python coaching.py evidence/coaching26 --replay | diff - evidence/coaching26/result.json
uv run python coaching_audit.py evidence/coaching26/result.json | diff - evidence/coaching26/audit.json
uv run python count_check.py evidence/coaching26/count.jsonl --replay | diff - evidence/coaching26/count.json
uv run python count_format.py evidence/coaching26/formats.jsonl --replay | diff - evidence/coaching26/formats.json
```

For a live run with the [pinned local profile](series26_protocol.md),
use a new directory and stream. The coach supplies one line of up to
500 characters at each prompt. The terminal shows only practice
material. To resume use a new directory, the original stream and
`--resume` pointing to the incomplete directory. Both transcripts
must match the regenerated prompts. The two diagnostic scripts are
specifically tied to the archived cycles01 study.

```sh
mkdir -p runs
uv run python coaching.py runs/fresh-cycles --stream fresh-cycles >runs/fresh-cycles.json
```
