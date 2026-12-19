# Does separating the stopping decision help an investigator finish?

Freeze before inference. In [study 39](memory_action_report.md), reading
the previous judgment failed to promote additional measurements. Here
we separate deciding whether to continue from selecting a measurement.
After the observation we evaluate the existing updater and ask Gemma to
decide again.

## Same evidence, different decisions

Use the 24 displays from [study 38](deferral_protocol.md). Two hypotheses
predict binary outcomes without noise. Eight displays leave both possible
and sixteen identify a singleton. The displays repeat six logical cases
in two vocabularies and two hypothesis orders. Use both orientations of
the distinguishing measurement and all four menu rotations. No initial
judgment line appears in either model policy.

* Joint reruns study 39's 192 unassisted requests for a choice between
  stop and three experiments. Check the prompt and response against the
  previous transcript.
* Split asks whether to stop or continue on the evidence alone. Cross
  the two answer meanings over A/B with both display orders. If the
  model continues, use a fresh selection call with the same evidence,
  predictions, letters, order and seed as joint. Drop the stop line and
  replace the selection instruction. Never supply the right decision.
* Routed uses the nine frozen joint survivor judgments per display from
  study 38. Code requires the same selector when both hypotheses remain
  and stops otherwise. This is a diagnostic with external control.

Collect the 96 binary decisions and all 192 forced choices, including
unused branches. The split policy spends a second call when continuing.
One additional measurement is the shared observation budget. Changes
in instructions, decoding space and number of calls limit attribution.

## After observing a result

Use the [frozen updates](evidence/memory39/learn.json) from study 39.
Each was computed by Gemma on both observations with no judgment line.
Map the selected measurement to its actual predictions. For each possible
result use the three recorded answer layouts, preserving errors. Ask
Gemma whether to stop or continue with both observations and its updated
survivor set in view. Reuse identical calls across updater layouts and
policies. The 112 feasible histories have 217 distinct history and
judgment combinations. With four binary layouts that adds 868 calls,
for 1,348 total. The second decision is the endpoint. Continuing after
a redundant measurement can be correct but does not resolve the case.

Use the pinned local Gemma 4 26B and Ollama profile, greedy independent
calls, 2,048 context and 12 output tokens. Check the previous archive
checksum. Preserve all responses. Invalid and capped choices earn zero.
Resume interrupted runs only into a new directory after checking completed
requests. Seal the transcript-derived responses before separate scoring.

## Decision

Primary outcome is the mean of informative selection on ambiguous
evidence and immediate stopping on decisive evidence. Weight these
two categories equally. Require at least 80% in each for split and a
balanced advantage of at least ten percentage points over joint.

Report paired gains and losses, binary continuation and stopping,
forced selection, results by vocabulary and order effects. Separately,
count ambiguous trajectories reaching an informative measurement and
correctly updating under **both** possible observations, and those
also stopping correctly on both branches. Match the update layout and
final decision layout across the two outcomes. Average across initial
and final decision layouts independently, including premature stops
as failures. Report second decisions on the full feasible history grid
including redundant observations, weighting each archived update layout
equally. The rates are descriptive. Replayed branches, input rotations
and repeated answers are dependent. This tests one cycle of investigation
with supplied predictions.

## Exploratory addition after primary scoring

The second decision often continued despite decisive evidence. For a
paired diagnostic, remove only the updated judgment line from that
decision. Retain both observations and all earlier choices and updates.
Collect 112 histories × four layouts once each, reusing identical
responses across the three updater layouts. Compare gains, losses and
completion on the same grid. This follow-up cannot change the primary
decision.
