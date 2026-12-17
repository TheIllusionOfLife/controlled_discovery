# Does talking to Codex change Gemma's unaided experiments?

Freeze before inference. One Gemma 4 26B trajectory consults the Codex
session operating this experiment. This is a new AI-to-AI study. It
does not read the human session. The coach knows the task design and
can see the practice case, strategy and learner's question. It receives
no evaluation instances or outputs before the dialogue closes. It may
give examples, ask questions and explain how to compare tests.

Use the [earlier measurement task](human_pilot_protocol.md) on a new
stream named exchange01. The learner proposes a method, tries four
practice menus and asks about the case with largest regret. After each
Codex response Gemma states its working method and decides whether to
ask a follow-up or stop. Limit the exchange to three replies. Record
the entire dialogue. No human reply, preset coach script or API key
is required. Codex acts as a participant via the terminal.

Keep the original method and compare three revision histories.

* Private revisits the case and initial question without a reply.
* Single receives only the first reply.
* Dialogue receives all replies. Single shares the first revision with
  dialogue. If Gemma stops immediately the two histories are identical.

Each revised history gets one method update per completed round and
one follow-up question or independent reflection before each further
update. Use matched seeds per stage. Only dialogue makes the extra
stop decisions. The controls inherit that horizon. Input lengths and
coach effort differ. This tests the whole exchange, including extra
content. It cannot isolate responsiveness versus replay.

Freeze all methods before building the 24 new evaluation menus.
Only the final method enters each new context. Use twelve single and
twelve dual target problems with the previous fixed-budget majority
scorer. Match seeds and shuffle execution order within menus. Reuse
identical methods. Require a two-point overall gain over both initial
and private, without losing to private in either subset, for a
descriptive signal. Separately require at least two replies and a
two-point gain over single for a follow-up signal. Report all arms
even if identical. One exchange cannot establish a population effect,
durability, human learning or independently operated peer benefits.

## Exploratory teach-back after the first exchange

The model stopped at one reply. Its summary appeared to reverse the
grouping variable. After scoring exchange01, design one new exercise
where the two calculations disagree. The original result stays frozen.
Codex now initiates a separate conversation using only the prior
dialogue method. Lock Gemma's worked answer before Codex responds.
Compare that inherited method with a revision after private review of
the attempt and a revision after Codex feedback on that same attempt.
Use the same revision seed and budget. Apply the same descriptive
criterion on a new panel, check01. The exercise was chosen in response
to a suspected error. It is neither a replication nor evidence of
benefit from autonomous follow-up. If the old method works on the
exercise, record that too.
