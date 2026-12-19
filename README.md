# Open World Discovery

Can an AI system keep improving as a scientist by learning from people and other AI systems? We test what it can do on its own after the conversation ends.

Our first question is how to choose an experiment that distinguishes competing explanations. In [controlled experiments (Blueprint B)](related_work.md), we vary what a peer has learned and measure whether its advice helps a model choose more informative tests on unfamiliar problems. The model weights stay fixed.

The [first human pilot (Blueprint A)](human_pilot_protocol.md) brings a volunteer's advice into this setting. A broader [open-world trial](peers26_report.md#decision-on-the-open-world-test) is still pending. It would compare learning through direct interaction with studying comparable material independently.

## Social learning experiments

- [Calibrate sensor choice across two Gemma models and response formats](relay_report.md)

- [Measure transfer headroom with sensor rankings and a blind control](relay_ranks_report.md)

- [Contrast confirmation, refutation and instructions on matched sensor records](relay_content_report.md)

- [Count inherited sensor errors after charging for the sender](relay_sender_report.md)

- [Test whether a noiseless check prevents copying false advice](relay_check_report.md)

- [Separate complementary measurements from the ability to combine them](relay_team_report.md)

- [Test disconnected reuse and interference from a correct team record](relay_handoff_report.md)

- [Compare printed applicability limits with filtering obsolete records](relay_scope_report.md)

- [Trace claims and verified evidence across three generations of researchers](relay_generations_report.md)

- [Test concentrated and distributed sharing when researchers can duplicate probes](relay_timing_report.md)

## Studies and evidence

| Study | What changes | Evidence |
|---|---|---|
| [Initial pilot](protocol.md) | Peer histories, private reflection and replay | [Five paired trajectories per arm](research_report.md) |
| [Calibration](calibration_protocol.md) | Letter assignment, display and decoding order | [Direct choice under three instructions](procedure_report.md#calibration) |
| [Procedure induction](procedure_protocol.md) | Outcome feedback and complementary evidence | [Transfer of learned arithmetic rules](procedure_report.md#transfer) |
| [Method discovery](discovery_protocol.md) | Correct, missing and scrambled feedback | [Target-sensitive transfer](discovery_report.md) |
| [Cumulative learning](growth_protocol.md) | Revising a method versus selecting fresh proposals | [Accuracy over three episodes](growth_report.md) |
| [Peer exchange](peers_protocol.md) | Mutual, one-way, matched and private learning | [Performance at matched budgets](peers_report.md) |
| [Six-episode replication](longitudinal_protocol.md) | Revision, fresh selection and random proposals | [Longer-run performance and exact random control](longitudinal_report.md) |
| [Experience accumulation](experience_protocol.md) | Which earlier observations, outcomes or rules are available | [Proposal quality before selection](experience_report.md) |
| [Guided exploration](exploration_protocol.md) | Two behaviorally distinct proposals per condition | [Search against every random pair](exploration_report.md) |
| [Representation discovery](representation_protocol.md) | Nonlinear formulas from local feedback | [Transfer and a limit of the old features](representation_report.md) |
| [Learning from whole experiments](aggregate_protocol.md) | Learn the grouping, formula and aggregation from anonymous records | [Transfer to two new families and the remaining ambiguity](aggregate_report.md) |
| [Active inquiry](inquiry_protocol.md) | Four observations under three hidden objectives | [Adaptive, preplanned, random and fixed inquiry](inquiry_report.md) |
| [Learning under uncertainty](uncertainty_protocol.md) | Fallible measurements and reversible belief updates | [Recovery and the impact of larger errors](uncertainty_report.md) |
| [Gemma 4 26B replication](replication_protocol.md) | Repeat the first three studies with a second model | [Choice changes and paired outcomes](replication_report.md) |
| [Gemma 4 26B on MLX](mlx_protocol.md) | Same panels with local MLX weights and a separate caching check | [Inference time and learning outcomes](mlx_report.md) |
| [26B method discovery](series26_protocol.md) | Correct feedback and two controls | [Target-sensitive transfer on the same blocks](series26_report.md) |
| [Hidden objectives](adaptation_protocol.md) | Change only the rewards on identical menus | [Which question serves each goal?](adaptation_report.md) |
| [26B retention](series26_protocol.md#retention-over-three-and-six-episodes) | Revision, selection and random search | [Three and six episodes](retention26_report.md) |
| [26B peer exchange](series26_protocol.md#independent-practice-and-exchange) | Distinct experience, matched practice and private updating | [Peer outcomes and field-test decision](peers26_report.md) |
| [Peer counterexamples](counterexamples_protocol.md) | Targeted, swapped, private and maximum-loss examples | [Correction and transfer](counterexamples_report.md) |
| [Independent specialties](specialties_protocol.md) | Identical lab readings with different feedback histories | [Transfer within and across fields](specialties_report.md) |
| [Combining specialties](composition_protocol.md) | Independent and sequential practice with identical data | [Unaided joint predictions](composition_report.md) |
| [Testing combinations](active_protocol.md) | Two adaptive measurements under three hidden circuits | [Transfer and query controls](active_report.md) |
| [Retaining hypotheses](delayed_protocol.md) | Five candidates, unreliable measurements and reuse of a procedure | [Recovery and limits of method transfer](delayed_report.md) |
| [Value of experience](experience_screen_protocol.md) | Exact planning under a shared instrument error rate | [Learning curve, calibration and the transfer ceiling](experience_screen_report.md) |
| [First human consultation](human_pilot_protocol.md) | One volunteer advises a local model on choosing an experiment | Private session with offline replay |
| [Gemma and Codex](dialogue_protocol.md) | Learner-controlled stopping and a separate worked example | [AI dialogue and private summary check](dialogue_report.md) |
| [Repeated coaching](coaching_protocol.md) | Three rounds of questions, forecasts, feedback and retained strategies | [Transfer and a numeric decoding diagnostic](coaching_report.md) |
| [Executing a learned procedure](execution_protocol.md) | Letter selection, count tables and restricted Python arithmetic | [Matched modes and exploratory retries](execution_report.md) |
| [Verified reuse](reuse_protocol.md) | Equal revision budgets, a persistent rule library and an optional tool | [Acquisition and transfer to two goals](reuse_report.md) |
| [When to use a procedure](applicability_protocol.md) | Separate naming, fit judgments and commands on the frozen library | [Matched label, order and wording effects](applicability_report.md) |
| [Matching objectives](matching_protocol.md) | Name the task and procedure separately, then compare the answers | [Decisions, accuracy and order effects](matching_report.md) |
| [Choose or decline](selection_protocol.md) | Offer both procedures and include tasks outside their scope | [Simultaneous choice and restricted objectives](selection_report.md) |
| [Extracting conditions](conditions_protocol.md) | Rearrange identical phrases to change the metric, target or population | [Paired actions, scope errors and instrument outcomes](conditions_report.md) |
| [Learning scope from outcomes](induction_protocol.md) | Hide procedure identities and transfer only a short note to unseen combinations | [True, shuffled and hidden outcomes with label swaps](induction_report.md) |
| [Revising executable rules](revision_protocol.md) | Compare private review, error counts and explicit contradictions on the same six examples | [Repairs, unseen combinations and overly narrow rules](revision_report.md) |
| [Testing simplification](simplification_protocol.md) | Choose one experiment when two rules fit the same examples | [Rule revision, experiment selection and paired outcomes](simplification_report.md) |
| [Choosing between hypotheses](hypothesis_choice_protocol.md) | Supply both rules and vary whether the model sees their predictions | [Experiment selection, paired updates and ambiguous observations](hypothesis_choice_report.md) |
| [Deciding when to stop](deferral_protocol.md) | Vary answer position, judge each hypothesis separately and allow another experiment | [Keeping both hypotheses and deciding to measure again](deferral_report.md) |
| [Acting on a saved judgment](memory_action_protocol.md) | Connect previous survivor judgments to optional experiments and update after new evidence | [Matched memory controls and two-observation replay](memory_action_report.md) |
| [Separating stopping from selection](stopping_protocol.md) | Decide whether to continue, select a measurement and decide again after updating | [Experiment choice and completion under both outcomes](stopping_report.md) |
| [Identifying conflicting predictions](contradiction_protocol.md) | Judge contradictions separately before combining two observations | [Paired reversals and retention of earlier evidence](contradiction_report.md) |
| [Answer format and updating](update_format_protocol.md) | Rotate letters and position independently, then request hypothesis names | [Consistency and correct responses to reversed evidence](update_format_report.md) |
| [Separate binary judgments](binary_update_protocol.md) | Ask about each hypothesis using opposite questions, then reverse observation order | [Evidence reversal, preservation and wording](binary_update_report.md) |
| [One observation at a time](single_update_protocol.md) | Compare one prediction with one observation and combine the judgments in code or with Gemma | [Comparison errors and vocabulary dependence](single_update_report.md) |
| [Feedback and transfer](comparison_transfer_protocol.md) | Review the same 32 judgments with or without correct answers, then pass only a self-written note to new comparisons | [Held-out words and the effect of a note length limit](comparison_transfer_report.md) |

**Feedback and transfer.** [Gemma answered all eight questions correctly](comparison_transfer_report.md) in 47/64 held-out layouts with feedback, 18/64 with answers hidden and 4/64 with no note. Restoring two overlength notes raised the hidden-answer control to 26/64 in a follow-up. Feedback fell five layouts short of the required 52.

**One observation at a time.** [Combining Gemma's isolated comparisons in code](single_update_report.md) raised paired success from 2/64 to 32/64. All 32 successes used red and blue. None used success and failure.

**Separate binary judgments.** [Asking about X and Y separately](binary_update_report.md) kept both hypotheses when appropriate on 52/64 decisions under both wordings. Only 2/64 pairs identified the right hypothesis under both possible results and both wordings.

**Answer format and updating.** [With A away from the first line](update_format_report.md), Gemma picked the first option 148/276 times and A 82/276 times. Without a printed menu it gave the same answer on all 138 conflict summaries, including opposite judgments.

**Identifying conflicting predictions.** [Showing Gemma its own conflict judgments](contradiction_report.md) reduced correct updates under both outcomes from 18.75% to 4.86%. Applying the elimination rule in code to those judgments solved 58.33% of pairs.

**Separating stopping from selection.** [Asking whether to continue first](stopping_report.md) raised useful selection from 6.25% to 55.86% on ambiguous evidence. Only 5.60% of paths also identified the right hypothesis and stopped under both possible observations.

**Acting on a saved judgment.** [Showing its own previous judgment](memory_action_report.md) led Gemma to stop on every ambiguous menu. Even a correct judgment produced zero useful choices. Without a judgment line it chose a useful experiment on 4/64 menus.

**Deciding when to stop.** [With short prediction tables](deferral_report.md), Gemma kept both compatible hypotheses in 67/72 joint judgments. Asked separately to act on the same evidence, it stopped on 59/64 menus and chose a distinguishing experiment on only 4/64.

**Choosing between hypotheses.** [Adding explicit predictions](hypothesis_choice_report.md) raised decisive experiment selection from 52.08% to 89.24%. When both hypotheses fit the observation, Gemma kept both just 13/384 times even with the predictions.

**Testing simplification.** [Gemma chose a decisive experiment](simplification_report.md) in 70/288 presentations versus 96/288 expected under uniform choice. Even with the decisive experiment supplied, it recovered both possible rules from their respective outcomes in only 1/96 histories.

**Revising executable rules.** [Showing Gemma the contradictions](revision_report.md) yielded consistent rules in 16/32 histories versus 11/32 after private review. Correct actions rose from 37 to 38 of 64, tying error counts alone. Half the 26 misses came from rules limited to exact examples.

**Learning scope from outcomes.** [Gemma's notes from accurate and shuffled results](induction_report.md) both reached 39.06% correct decisions. Notes without outcomes reached 47.92%. A symbolic learner given the binary fields and a rule language recovered every held-out action from six records per history.

**Extracting conditions.** [Gemma named three fields separately and a program selected the procedure](conditions_report.md). Correct decisions reached 91.88% versus 61.25% for one classification and 34.17% for free choice. The all-pairs task reached only 67.50%, below the 80% requirement for each goal.

**Choose or decline.** [Gemma chose the right procedure or declined both](selection_report.md) on 36.11% of presentations. Comparing names reached 43.89%. With correct procedure tags supplied, Gemma still identified just 1/30 restricted pair tasks as outside scope. A keyword rule classified all eight task templates correctly.

**Matching objectives.** [A program comparing two names supplied by Gemma](matching_report.md) made 90% correct decisions about when to use the learned rule, versus 66.25% for joint judgments and 48.75% for free choice. Compared with free choice, matching gained 1.40 points on distinguishing pairs and lost 0.53 on prediction. One cached naming error accounted for every matching mistake.

**When to use a procedure.** [Gemma named the purpose correctly in 19/20 probes](applicability_report.md). With an explicit description, it rejected the learned procedure on just 4/20 incompatible tasks. Word commands gained 3.16 points on prediction but triggered execution on every incompatible trial.

**Verified reuse.** [Individual Codex replies](reuse_report.md) yielded verified rules in 5/8 histories, compared with 2/8 for fixed advice and 1/8 for private review. When Gemma chose whether to use them, prediction tied fixed advice at 70.29%. All decisions to delegate to an available rule occurred when that action was listed second.

**Executing a learned procedure.** [Three of eight coached formulas](execution_report.md) computed exact scores across 620 possible count tables. The primary Python advantage over private practice was only 0.73 points. In a later diagnostic, retrying failed formulas produced six exact rules and a 4.09-point advantage on a new panel. A neutral retry matched the coached result after explicit error feedback.

**Repeated coaching.** [Three rounds with Codex](coaching_report.md) ended at 67.53% versus 67.36% for private review and 68.92% initially. In a follow-up, Gemma solved 46 of 48 supplied sums in plain text and one under a JSON string enum on identical prompts.

**Gemma and Codex.** [Gemma stopped after one reply](dialogue_report.md). Exactly eight of 24 test choices changed and accuracy fell by 1.39 points. On a fresh panel, correcting a counting error gained 1.04 points over the inherited method. The advantage over self-review disappeared when the comparison used its summary alone.

**Blueprint A · Human input.** [The first human pilot](human_pilot_protocol.md) asks whether a strategy revised after a real conversation helps on fresh tasks. The comparison includes the original strategy and equally budgeted self-revision. Participant records stay local.

**Value of experience.** In an [exact simulation](experience_screen_report.md), eight related devices raised accuracy from 83.87% to 87.13%. The maximum gain from choosing between the two procedures was 3.91 points, below the four-point requirement for a model experiment. Eleven known-answer calibration readings achieved a similar result.

**Retaining hypotheses.** [With 10% measurement error](delayed_report.md), keeping five candidates raised accuracy from 78.92% to 83.78%. Gemma beat random measurement by 3.03 points. Delaying elimination gave no overall gain. Even perfect selection from the four offered procedures could improve on blind selection by only 0.83 points.

**Active composition.** [Testing a shortlist of three programs](active_report.md) raised held-out binary accuracy from 68.75% to 85.42%. Random measurements reached 80.48%. Keeping all five offered forms and splitting them greedily reached 93.23%. Independent and sequential training again yielded the same component pairs.

**Phase 2 · Independent specialties.** On new lab tables, [two complementary rules](specialties_report.md) were acquired together in 23 of 24 blocks when the interpreter listed each candidate’s predictions. Raw readings yielded zero such pairs. In the [exchange experiment](composition_report.md), automatic intersection reached 98.09% but the model’s own combination reached 21.01%. Solo practice produced the same rule pairs in all 48 directions, leaving the social contribution unresolved.

**Can a peer expose a useful mistake?** [Targeted counterexamples](counterexamples_report.md) changed the first question on 41.86% of unseen tasks relative to the initial method. Prediction improved by 0.34 points, with a difference of +0.25 against swapped examples and −0.36 against private practice. The transfer criterion failed.

**What changed with 26B?** Across 1,429 new local calls, [correct feedback](adaptation_report.md) helped the model switch between two hidden goals. The gain over blind prediction was only 0.43 points. [Six rounds of revision](retention26_report.md) gained 3.37 points, while random proposals with the same validation reached a similar final score. [Reciprocal exchange](peers26_report.md) changed the first question in one of 24 blocks compared with one-way advice. The open-world test remains pending.

**Gemma 4 26B on MLX.** The same 1,928 calls took 38 min 32 s on MLX and 27 min 50 s on Ollama. With MLX, private feedback improved information in five of 12 blocks, below the required nine. The [comparison](mlx_report.md) includes both the original timing and an extra run reusing the common instruction prefix.

**Gemma 4 26B on Ollama.** Proposed methods changed the sequence of experiments on 47 of 150 development trials, compared with 3 for E4B. Only four of 50 proposals improved development accuracy. Different and same-history peers both yielded 71.50% on the frozen test. In a separate [rule induction run](replication_report.md#can-feedback-improve-an-executable-rule), private feedback gained 0.189 bits but prediction accuracy improved by only 0.46 percentage points.

**Learning under uncertainty.** After four planned measurements with small errors, likelihood weighting selected an optimal experiment on 98.78% of new systems. Exact-match voting reached 87.89% and irreversible elimination reached 81.73%. The [uncertainty report](uncertainty_report.md) explains when a misleading first measurement caused a lasting error.

**Active inquiry.** Across the first four observations, the active learner chose an optimal probe on new tasks 78.07% of the time. Random sampling achieved 73.14% and a sequence designed before seeing any answers achieved 77.25%. The [inquiry report](inquiry_report.md) separates the benefit of choosing informative experiments from the additional value of adapting the sequence to feedback.

**Learning from whole experiments.** With only whole-experiment rewards, symbolic search recovered the intended grouping in 47 of 48 blocks. Accuracy on two new task families reached 83.37%, versus 77.81% for random search with the same number of program predictions. Testing every program on just six examples reached 81.55%. The [report](aggregate_report.md) explains why one block remained ambiguous. This study uses a finite program language and runs entirely offline.

**Local feedback.** A symbolic search using finer observations recovered a formula that reached 85.30% on new tasks. The model scored 77.96% with the same practice data. The [representation report](representation_report.md) shows why a formula the model frequently proposed gives every experiment the same score.

**Guided exploration.** With two distinct proposals per block, the model reached 78.71% after validation. Uniform random search averaged 78.99% and the statistical guide reached 83.49%. See the [guided search report](exploration_report.md).

**Experience accumulation.** In 48 fresh blocks, giving the model all prior observations improved proposal accuracy by 0.78 percentage points over starting fresh and 0.14 points over scrambled rewards. A statistical rule fitted to the same data reached 82.69%. Model revision reduced it to 80.93%. The [report](experience_report.md) separates the benefit of keeping a previously selected rule from the effect of revising it.

**Earlier six-episode study.** In a separate 48-block run, the revised system rose from 78.46% to 80.32% over six episodes. Selecting among uniformly random proposals after the same start reached 81.97%. Integrating over every possible random sequence yielded 81.70%. The initial three-episode gain did not replicate at the prespecified two-point threshold.

The first study used natural-language methods. The follow-up asks the model to write a scoring rule once and uses a fixed arithmetic interpreter on new tasks. Compare conditions within each study. Their test families and interfaces differ.

## What the first three follow-ups found

1. **Discovery.** Verified feedback improved accuracy by 0.76 percentage points over missing outcomes, below the two-point threshold. A useful rule was expressible, but 25 of 48 learned rules tied every choice.
2. **Cumulative performance.** The revised system improved by 3.07 points over its initial procedure. It finished only 0.38 points ahead of retaining the better of fresh proposals. The specific benefit of revising a previous method remains uncertain.
3. **Peer exchange.** Over the two rounds after exchange began, mutual learning scored 0.79 points below sequential private practice. Only three of 24 blocks retained a different method because of a reciprocal reply.

Each report links the criteria, transcripts, controls and uncertainty estimates. The later experiments used new blocks and the same target-aware representation. The online ecosystem remains untested.

## Reproduce

Run from this directory. Python 3.12.13 is pinned in .python-version. Offline analysis and tests use only the Python standard library. Fresh [MLX inference](mlx_protocol.md#reproduction) uses a separate environment. The original run used an Apple M2 Pro and Ollama 0.22.1 on loopback, with a local Gemma 4 E4B Q4_K_M model. Use the digest in the run configuration to check the weights. A tag alone does not pin weights. No paid API, user account or social integration is required.

For the offline checks and transcript reconstruction, use the following commands. The audit creates a temporary ledger, reruns the experiment using each recorded decision, verifies every prompt, event and score, then compares the paired analysis. It never loads a model.

```sh
uv run python -m unittest -v
uvx ruff@0.14.2 check .
uvx ruff@0.14.2 format --check .
uv run python audit.py evidence/v1 | diff - evidence/v1/audit.json
uv run python replication.py evidence/gemma26 --mode replay | diff - evidence/gemma26/summary.json
uv run python mlx_replication.py evidence/gemma26-mlx --replay | diff - evidence/gemma26-mlx/summary.json
uv run python calibration.py --replay evidence/calibration.jsonl | diff - evidence/calibration.json
uv run python procedures.py --replay evidence/procedures.jsonl | diff - evidence/procedures.json
uv run python sensitivity.py | diff - evidence/sensitivity.json
uv run python discovery.py --replay evidence/discovery.jsonl | diff - evidence/discovery.json
uv run python growth.py --replay evidence/growth.jsonl | diff - evidence/growth.json
uv run python peers.py --replay evidence/peers.jsonl | diff - evidence/peers.json
uv run python longitudinal.py --replay evidence/longitudinal.jsonl | diff - evidence/longitudinal.json
uv run python search_control.py | diff - evidence/search_control.json
uv run python experience.py --replay evidence/experience.jsonl | diff - evidence/experience.json
uv run python -c 'import json, exploration; print(json.dumps(exploration.calibration(), indent=2))' | diff - evidence/exploration_calibration.json
uv run python exploration.py --replay evidence/exploration.jsonl | diff - evidence/exploration.json
uv run python -c 'import json, representation; print(json.dumps(representation.calibration(), indent=2))' | diff - evidence/representation_calibration.json
uv run python representation.py --replay evidence/representation.jsonl | diff - evidence/representation.json
uv run python aggregate.py --calibrate | diff - evidence/aggregate_calibration.json
uv run python aggregate.py | diff - evidence/aggregate.json
uv run python ambiguity.py | diff - evidence/ambiguity.json
uv run python inquiry.py --calibrate | diff - evidence/inquiry_calibration.json
uv run python inquiry.py | diff - evidence/inquiry.json
uv run python uncertainty.py --calibrate | diff - evidence/uncertainty_calibration.json
uv run python uncertainty.py | diff - evidence/uncertainty.json
```

For fresh inference with the weights already installed, start an isolated local server in a separate terminal.

```sh
OLLAMA_HOST=127.0.0.1:18473 OLLAMA_NO_CLOUD=1 ollama serve
```

Then run the following commands. Output directories must be new. Use a different directory for each replication. A seeded inference rerun can still vary with the backend and hardware.

```sh
OLLAMA_HOST=127.0.0.1:18473 ollama list
uv run python pilot.py runs/replication --first 100 --blocks 5 --tasks 10
uv run python audit.py runs/replication
uv run python calibration.py runs/calibration.jsonl
uv run python procedures.py runs/procedures.jsonl
```

New studies use `series26.py` with `gemma4:26b` on Ollama. Historical E4B commands keep their original model for replay. The provider boundary is a call returning text, token counts and latency. The included inference backend is Ollama. It needs chat, JSON enum support and disabled thinking. The other adapter reads actual recorded decisions for audit. Do not substitute weights in the middle of an experiment. A new model or prompt defines a new study. For a quick end-to-end check, use an unused block such as 9000 with one block and two tasks.

## Procedure induction

The follow-up supplies two counts per experiment. A separate interpreter evaluates the model’s arithmetic expression over the counts. It accepts only the bounded operations listed in the [protocol](procedure_protocol.md) and never executes model-provided Python. An invalid formula selects the first available probe and stays in the analysis. Each new inference run requires a fresh output path. Offline replay uses the frozen response to each matching prompt. It reconstructs the experiment without making a claim that re-running the model itself is deterministic.

## Initial pilot setup

A deterministic four-bit system has eight candidate laws. The simulator shuffles the input configurations, exposing eight possible probes and reserving eight targets. Each probe is shown as an anonymous letter followed by possible outcomes, one per surviving law. For example, with four survivors, A giving 0000 teaches nothing. B giving 0011 eliminates half of the possibilities whichever outcome occurs. This distinction transfers across systems. No test-selection heuristic is supplied to the model in the initial method.

The model chooses one available letter at a time. The evaluator commits a majority prediction, reveals the result and removes incompatible laws. After two probes it commits eight predictions and scores them against the hidden law. The true law and withheld outcomes stay in a trusted Python process. The local inference process receives only the prompt and output format, with no agent tools, file access interface, social channel or executable responses. Network access for inference is restricted by the client to loopback. This data boundary provides no OS-level isolation for executing agent code.

The true candidate is uniform, so the binary entropy of a probe's column is its expected information gain in bits given the history. The sum is evaluated along the realized path. It can disagree with accuracy on the eight targets. A high-entropy probe need not distinguish the laws whose target predictions differ most. The greedy balanced-split reference is a diagnostic, not an accuracy upper bound.

## Design and artifacts

- Each block contains five paired trajectories and a shared initial snapshot. Two episodes of practice and development precede evaluation. The frozen control and the facts-only control are fresh inference sessions. The policy-only session is itself the transfer into a fresh scientist. The evaluator never feeds scores from the test panel back into learning.
- Each trajectory uses 16 task trials before freezing. This includes practice by both roles, three incumbent and three proposal trials per episode. All have two probes. Both roles use the same base model. Peer pre-exposure uses the initial probing strategy and accumulates private records. Solo uses the same extra work as private practice. A reset peer performs that work but cannot see it when giving advice.
- Each choice allows eight output tokens. Questions, responses and instructions each allow 160, with an additional 600-character limit. The fixed context is 4096 tokens. Each interactive arm gets 38 model calls before evaluation. Replay uses 36 plus two existing donor responses. Test budgets are two calls per task. Actual tokens differ by prompt. A zero cost field means zero direct API fees. Compute, power and hardware costs are outside this accounting.
- The versioned source is in benchmark.py and pilot.py. The configuration includes code hashes, model digest, runtime and block range. The event log includes prompts, responses, lineage, recorded predictions, outcomes, elapsed inference durations, and usage. The SQLite database indexes frozen methods. All frozen methods are also in the log. The audit accepts raw JSONL or gzip. The paired results and audit summaries are JSON.
- The independent unit is a complete paired block. Seeds align conditions, and the initial snapshot runs once per block. Comparison arms share test tasks and the replay pair shares advice. Do not pool task outcomes as independent agents. No seed is secret from the researcher. Sealing is enforced within the runner by ordering, restricted prompts and policy hashes, not cryptographic escrow.

## Exploratory position check

Read the existing diagnostic or, with the same local server running, collect a new recording into a fresh file.

```sh
uv run python -c 'from diagnostic import aggregate, json; print(aggregate(list(map(json.loads, open("evidence/diagnostic.jsonl")))))'
uv run python diagnostic.py runs/diagnostic-new.jsonl
```

The follow-up is separate from the frozen experiment. It compares the goal with an authored procedure on paired easy menus. The display order is unchanged when the constrained decoding enumeration is reversed.
