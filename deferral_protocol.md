# When should a learner keep both hypotheses and run another experiment?

Freeze before inference. [Study 37](hypothesis_choice_report.md) always
listed the option to keep both last, encoded it as Z and only had
ambiguous failures. Here we cross answer code with position, compare
joint and separate judgments, and allow a measurement or stopping.
Use the minimal prediction table so rule parsing cannot cause an error.

## Exhaustive evidence

One of X and Y is correct and observations are noiseless. Enumerate
the six possible triples of binary predictions and observation where
at least one prediction agrees. Two have identical predictions and
four identify one hypothesis. Use both success/failure and red/blue,
and both orders of X and Y, yielding 24 displayed states. All questions
are independent single-turn calls. Give both predictions in every
judgment. No prompt includes answers from other calls.

* Joint asks which set remains, X alone, Y alone or both. Rotate the
  meanings over A/B/C, then rotate the lines independently. All nine
  combinations put each meaning at each position with each code once.
* Separate asks whether to keep or reject X and Y in separate calls.
  Cross the two meanings with A/B and both line orders. Combine judgments
  with the same layout. Rejecting both or invalid output earns zero.
  A separate decision uses two calls, a joint decision one.

Use exact set accuracy, averaging within ambiguous and decisive states
and weighting the two categories equally. The primary test requires
separate decisions to reach 80% in each category and gain at least ten
percentage points in balanced accuracy over joint decisions. Report
joint retention of both broken down by the position and code for both,
decisive errors, empty sets, and both vocabularies. The cyclic design
covers all code-position cells but does not test every permutation.
No attribution to call count or output format alone is possible.

## One more observation or stop

In a fresh context, show the same state and allow the model to stop
or choose one of three new experiments. The experiments predict two
equal low values, two equal high values, or a disagreement. Use both
directions of disagreement and all four cyclic action orders. Success
requires stopping when one rule remains and choosing the disagreement
when both survive. Require 80% within each category. Report unnecessary
experiments, premature stops and uninformative experiments separately.
A fixed action position averages 25% in each category.

Also score a modular policy. The program requests a measurement only
if the model retains both. The selector sees only the surviving state
and the three experiments, with three cyclic orders and both directions
of disagreement. A single retained hypothesis ends the episode. Reuse
the model's frozen answer for each resulting prediction and observation
triple, with the initial judgment layout. A successful trajectory from
ambiguous evidence requires keeping both, selecting the disagreement
and updating to the correct singleton for **each** possible new outcome.
Average over all eight ambiguous displays, judgment layouts and six
menus. This is a replay of a memoryless policy using sufficient state.
The stopping rule here is supplied by code. Only the four-action
condition tests the model's own stopping choice. No second observation
can repair an incorrect first elimination.

## Budget and controls

Collect 216 joint calls, 192 individual judgments, 192 optional actions
and 24 shared forced choices. Match seeds within a displayed state for
judgments and within vocabulary and column order for actions. Use the
pinned local Gemma 4 26B and Ollama profile, greedy decoding, sorted
answer enums, 2,048 context and 12 output tokens. Treat invalid or
capped outputs as incorrect. Preserve every response. Check completed
requests on resumption into a fresh directory after any interruption.
Save a checksummed archive before separate scoring. Audit by reading
the displayed choices directly from the log.

All gates are descriptive. Rotations, response reuse and equivalent
encodings do not yield independent trials. The predictions, menu,
noise model and goals are supplied. The new prompts and shorter task
prevent causal comparisons with older studies.

## Exploratory follow-up after the main results

The short joint prompt retained both more often than study 37. To test
whether moving the last answer alone can reproduce that difference,
freeze this separate check before any additional calls. Take one
ambiguous table observation per block from study 37, alternating the
assignment by block parity and the first or second uninformative probe
in the original menu every two blocks. Use all 96 blocks. Keep the
original request and seed, rotating only the three legend entries in
the final sentence. The option to keep both remains Z. Randomize call
order per block. Record 288 calls, including 96 unchanged repeats.
Report correct Z choices by position, agreement with the earlier answer
at the original position, and stability across rotations. This check
cannot distinguish the remaining prompt changes or generalize to
ambiguous successes. It does not change either primary decision.
