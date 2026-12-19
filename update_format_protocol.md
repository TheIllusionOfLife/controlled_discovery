# Does the answer format hide evidence-sensitive updating?

[Study 41](contradiction_report.md) found that Gemma chose A on all
138 requests when given only the two conflict judgments. A was always
the first printed option and first in the decoding list. Freeze this
comparison before inference. Preserve the original judgments, premises,
model, seeds and output budget.

## Requests

The [previous log](evidence/contradiction41/only.jsonl) contains 46
combinations of a seed and two judgments, with five distinct judgment
texts. For each combination interleave the following 17 calls in a
seeded random order.

* Code crosses three cyclic assignments of meanings to A, B and C with
  three cyclic rotations of the printed lines. Keep the decoding list
  A, B, C. Compare the 138 unchanged requests with study 41. When A
  moves away from first place, count selections of A and of the first
  option separately.
* In two additional calls keep the original unrotated menu fixed and
  rotate just the order of the allowed output strings. Compare each
  answer with the unrotated reference. This checks sensitivity to the
  supplied order, regardless of how the runtime processes it.
* Menu removes the letters and asks for the surviving hypotheses by
  name. Rotate the printed names while keeping the decoding list fixed.
* Name removes the menu too. Rotate only the decoding list. The three
  accepted strings are Xのみ, Yのみ and 両方 in both name conditions.

Separately repeat the name condition on [all 80 raw histories](evidence/contradiction41/learn.jsonl)
without a conflict line. Retain the observations and original seed.
Compare with the 240 archived direct coded responses. These calls
measure a change of format on raw evidence. They are outside the
primary decision.

Collect 782 summary calls and 240 raw calls with the pinned local
Gemma 4 26B profile, greedy decoding, 2,048 context and 12 output
tokens. Each call starts fresh. Invalid and capped answers fail and
cannot establish consistency. Resume only from verified complete
prefixes into a new directory. Seal the answers before scoring.

## Decision

For eight original seeds the second judgment can exclude X or exclude
Y while the first excludes neither. With an identical layout on both
branches require Y alone and X alone respectively. Weigh each seed
and layout equally. Require at least 80% correct pairs for name and a
gain of at least ten percentage points over code. Require no losses in
accuracy on either redundant control with the archived model judgments.

Report the same semantic answer across every layout for each input,
separately from accuracy. Score the supplied labels literally for the
46 summary inputs. Then reconnect the model's actual judgments,
including mistakes, to study 41's paired histories, preserving both
intermediate rotations. The 16 informative pairs and 16 ambiguous
controls each yield 144 cases per final layout. There are 288 decisive
controls per layout. Report the raw comparison separately on 16 pairs,
16 ambiguous and 32 decisive histories with three layouts each.

These are dependent replays. Names change the instruction and allowed
tokens. A stable response can still be uninformative. Repeated seeds
and layouts do not create additional logical problems.

## Exploratory test after primary scoring

The no-menu requests never returned 両方. Repeat all 138 name and
240 raw calls, replacing only 両方 with XとY in the allowed outputs.
Keep the prompt, order, seed, other responses and cap fixed. Compare
decoded responses, pairs and redundant controls. This changes the
available token sequences and does not identify the cause of any
difference. The main decision remains fixed.
