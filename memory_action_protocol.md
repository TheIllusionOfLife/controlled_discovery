# Can a recorded survivor judgment change the next experiment?

Freeze before inference. In [study 38](deferral_report.md) Gemma often
kept both hypotheses yet stopped when asked what to do in another
context. Connect those decisions with a single line of external memory.

## Paired decisions

Take all 216 archived joint judgments, including mistakes. Each of the
24 noiseless evidence displays has nine previous answers with different
option codes and positions. Decode them as X alone, Y alone or both
using the original mappings. Preserve each answer separately.

Rebuild the exact 192 optional requests from study 38. Each display has
two directions of disagreement and four rotations of three experiments
and stop. Keep the original seed, wording, predictions and action menu.
The new line appears immediately after the observation. Use one of five
possible inputs for every request, shuffled by display in seeded order.

* None repeats the historical request unchanged.
* Blank adds the two judgment fields with both values unknown.
* Three interventions set the fields to keep or reject according to
  X alone, Y alone or both. Use the order of the predictions.

These 960 calls cover all possible inputs. Reuse identical decisions
within a menu to evaluate six policies. Own injects the archived
judgment for the same evidence and layout. Other averages over the
five different evidence states with the same vocabulary, hypothesis
order and judgment layout. Each donor has equal weight, including
when its judgment happens to agree. This preserves the marginal
distribution across states but excludes self. None and blank use their
respective calls. Oracle injects the correct set and always-both injects
both in every case. The last two are diagnostic controls. The model
never sees a policy label or an instruction to trust the note.

## After a measurement

For each state collect new responses for every possible second
prediction pair and outcome consistent with at least one initially
viable hypothesis. There are six possible rows per ambiguous display
and four per decisive display. Supply both observations, no injected
judgment, and ask which hypotheses remain in a fresh session. Rotate
the three meanings across fixed A/B/C answer positions. Use one seed
per initial display. These 336 calls include redundant measurements.
Evaluate the selected branch by matching its predictions and realized
outcome to these saved updates. A stop has no follow-up. The action
is the only stage receiving the external judgment.

Use the study 38 Gemma 4 26B and Ollama profile, greedy independent
calls with 2,048 context and 12 output tokens. Persist all 1,296 events.
No retries for invalid or capped answers. They earn zero. After a
transport interruption check the completed request prefix before
continuing into a fresh directory. Seal the responses with a checksum
before scoring in a separate process.

## Decision

Measure selection of the informative experiment on ambiguous evidence
and stopping on decisive evidence. Give these strata equal weight.
Require own to reach 80% on each and gain at least ten percentage
points in balanced accuracy over **each** of none, blank and other.
Report premature stops, redundant measurements, paired changes, repeat
agreement and results by vocabulary.

Separately, count a resolved ambiguous trajectory only when the policy
selects the disagreement and the updater returns X alone when X is
true and Y alone when Y is true at the same answer layout. Average
over all three layouts and all starting judgments and menus. Report
the stricter subset also requiring a correct initial stored judgment.
Audit the updated survivor sets against both observations, including
uninformative experiments. These are replayed trajectories with shared
responses. Six underlying logical states, code rotations and reused
judgments cannot be treated as independent samples. The supplied
predictions, grammar and single-step horizon limit generalization.
