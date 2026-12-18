# Does seeing the contradictions help a model repair a rule?

Freeze before inference. [Study 34](induction_report.md) found no transfer
advantage for free-form notes from true outcomes over shuffled outcomes.
Here we isolate rule generation. A fixed checker can execute the proposed
rules, disclose errors and enforce a common memory policy. Only feedback
during revision varies between conditions.

## Task and prior information

Reuse the [study 34 environments, splits, outcomes and instrument panels](induction_protocol.md).
In each of eight environments the two procedures are opaque and have
different optima. Each of four folds hides the same target and population
combination under both objectives. The model gets the six remaining
three-bit requests with the successful procedure or neither. Each history
starts from scratch. The 64 transfer actions are held out from their own
history. The family and the test panels have been studied before.

Supply binary encodings of metric, target and population. Each tool gets
one pattern with three positions, each either 0, 1 or a wildcard. A tool
predicts success if every fixed position matches. Gemma writes the pair
as constrained JSON. Supply neither the true patterns nor their lengths.
The checker compares the predicted **set** of successful procedures to
the actual set on every training row, including double predictions.
Malformed, duplicate-key and truncated answers fail verification.

## Matched interventions

Share one initial proposal per history. For each condition always request
two successive revisions, even after success. Each revision sees the same
original six records and that condition's immediately preceding proposal.
Use a format warning in all conditions after a parse failure.

* Review asks for a fresh check against the records.
* Count adds the number of mismatched rows.
* Errors adds that count and all mismatched requests with predicted and
  observed successes.

Run the conditions in seeded order. Use separate calls with no chat history,
the pinned local Gemma 4 26B and Ollama profile from study 34, greedy
decoding, a common seed per fold and step, 2,048 context tokens and 64
output tokens. There are 32 initial calls and 192 revision calls. Check
request equality before reusing a completed prefix after interruption.
No answer retries. Call counts and output limits match, prompt lengths vary.

Store the first pair with zero mismatches among the three attempts in
each condition, or no rule. Also store the verified initial proposal alone.
Seal the archive with a checksum before a separate transfer process. Recheck
every saved pair. Execute it on the two unseen requests. A unique match
uses that tool. No match, a collision or no rule uses self. No model sees
a transfer case or gets to choose among passing rules. The checker supplies
no replacement rules.

## Decision and diagnostics

Primary outcome is the number of correct actions over all 64 decisions,
including fallback. Require errors to gain at least ten percentage points
(at least seven extra correct decisions) and win strictly in at least six
of eight environments against **each** of review and count. Report initial
performance, coverage, repairs and losses, raw proposal performance before
filtering, correct choices by action, paired wins and losses, label swaps
and instrument utility using study 34's same direct choices for self.
Use the stored choice on each panel even if a tool would have done better.

Compare with always self, exact shortest conjunctions and the expected
score of choosing uniformly among all fitting pairs within each history.
Enumerating all 729 pairs before inference found eight histories with
one fit, sixteen with two and eight with four. In the latter 24 the fits
disagree on transfer. Uniform selection among fits averages 75% correct,
always self 50% and shortest rules 100%. These baselines have different
search budgets.

All thresholds are descriptive. Histories reuse outcomes, paired label
swaps, folds and initial proposals. This tests a supplied representation,
an external verifier and deterministic execution in one finite family.
It cannot isolate the effect of changing the interface since study 34,
establish autonomous verification or show learning in the model weights.
