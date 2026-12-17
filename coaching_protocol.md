# Can repeated correction improve independent measurement choice?

Freeze before inference on stream cycles01. The [previous dialogue](dialogue_report.md)
exposed a counting mistake and an uncontrolled worked example inside
one retained method. Separate the arithmetic check from the decision
and enforce a common memory format. This is a single Gemma 4 26B
trajectory with three paired rounds. No human participant data enters.

## Exposure

Each round uses two new menus from the [measurement task](human_pilot_protocol.md).
Start with eight candidates and one prediction target. Next use twelve
and one, then twelve and two. Each candidate is equally likely. Scoring
always counts majority hits separately within each observed group and
target. Live and private start with the same model-authored strategy.
Each makes ten calls per round with matched seeds and budgets.

1. Choose a test on the opening menu, receive the correct hit counts
   for all tests and formulate a question.
2. Live receives an answer from this Codex session. Each arm writes
   a provisional strategy and applies it on the second menu.
3. Record the direct choice, predict the hits for each test in four
   isolated calls and declare readiness before seeing the answer.
4. Give both arms the verified counts. Codex also reviews the live
   attempt. Each arm writes a final method. Only this method persists.

The third round also starts a reset learner from the original strategy.
It works the same menus with its own attempts and receives copies of
the third live answer and review. Those messages may implicitly convey
earlier learning. This comparison probes the additional value of
retained strategy under the same final messages. It cannot isolate
every effect of earlier history. Coach time and input tokens are extra.

At all strategy stages require one nonempty line of at most 80 characters,
without decimal digits, Latin test letters A through D, or the Japanese
example marker 例えば. Reject the whole invalid output and retain the
last valid strategy. Start with the task goal as fallback if necessary.
Save all attempts. The format filter does not guarantee semantic purity.

## Sealed evaluation

After all updates, freeze the initial, six live and private checkpoints
and the reset method. Use 24 fresh matched menus, twelve each with
eight candidates and one target or twelve candidates and two targets.
Reuse identical methods within a menu. Primary outcome is expected
prediction accuracy of the model's direct choice. A coaching signal
requires the last live method to gain at least two percentage points
over both initial and final private. Accumulation additionally requires
two points over both first live and reset. Intermediate dips are reported.

Separately audit the first six menus of each half for initial and both
final methods. Have Gemma predict each test's hit count independently.
Report exact counts, choices obtained by maximizing predicted hits with
ties to the first test, and direct choices on those same menus. This
secondary check uses four calls per case. It is not budget matched to
a direct choice. The model never sees held-out scores. No test output
is available during consultation. No sampling inference from repeated
menus, no claim of model weight learning or long-term autonomy.

## Exploratory counting diagnostic

After observing two exact forecasts out of 48 with the final coached
rule, repeat those same 48 queries under four additional hints. Keep
the selected test, base problem, final rule, option list, seed, decoder
and budget fixed. Clarify the calculation, supply each group's two
counts, supply the addition of maxima or supply the number to copy.
Run every condition. The prompts provide progressively stronger help
and differ in length. They cannot establish that a particular internal
operation caused the original error. These extra calls never update a
method or the primary decision.

## Exploratory decoding check

The addition prompt returned the first addend in 47 of 48 cases.
Reuse the recorded enumerated results and cross the original expression
with a spaced, delimited equation, with and without the JSON string
enum. Also repeat the original 48 unaided count prompts without the
enum. Keep the weights, sampling seed, temperature, generation limit,
thinking setting and context size fixed. A free response must contain
only an integer after whitespace stripping and end normally. Count all
invalid and truncated responses as errors. Do not retry them.
