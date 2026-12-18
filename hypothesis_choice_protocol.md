# Can a model distinguish and eliminate two supplied hypotheses?

Freeze before inference. In [study 36](simplification_report.md) the
model had to produce the rule. Here the experimenter supplies both
consistent rules and asks for choices only. Separate the choice of
measurement, the interpretation of decisive evidence and the decision
to keep both hypotheses when the evidence is inconclusive.

## Cases and interventions

Reuse all 96 four-bit histories, the four past observations, the same
three possible experiments and the unused test input from study 36.
Two patterns fit each history. One has one wildcard and the other has
two. Tell the model that one hypothesis is true. Assign the patterns
to X and Y in both orders. Each rule appears first and second.

* Rules shows both patterns. The model must work out their predictions.
* Table adds each pattern's predictions alongside the displayed inputs.
  The program supplies the predictions. Only the displayed experiment
  gets predictions during updating.

For selection rotate all three experiments, keeping the A/B/C decoding
order. Exactly one experiment has disagreeing predictions. The other two
both predict failure under both hypotheses. The held-out input is
absent from the block's prompts. No observation enters selection.

For updating present **one** experiment and outcome. Ask which hypotheses
survive, with X or Y meaning only that rule, and Z meaning both. Query
all four possible observations in fresh contexts regardless of selection.
There are two outcomes on the decisive experiment and one shared outcome
on each other experiment. Reuse the answer to each observation across
menu rotations. This measures consistency under counterfactual outcomes,
without conditioning the updating sample on successful selection.

Within block, shuffle the four combinations of arm and assignment by a
fixed seed. Match decoding seed within stage and block. Use the pinned
local Gemma 4 26B and Ollama profile, greedy independent calls, 2,048
context tokens and 12 output tokens with a three-label enum. Record all
96 × 2 × 2 × (3 + 4) = 2,688 calls. Invalid or capped outputs earn zero
credit. After an interruption verify completed requests before continuing
in a fresh directory. Freeze all choices with a checksum before scoring
in a separate process.

## Endpoints

Evaluate each arm on all of the following descriptive criteria.

1. Choose the distinguishing experiment on at least 60% of 576 menus.
2. Correctly identify the sole remaining rule under **both** possible
   outcomes on at least 60% of 192 block and assignment pairs.
3. Preserve both rules on at least 80% of 384 ambiguous observations.
4. Choose the distinguishing experiment **and** pass the paired update
   in at least 40% of 576 menus.

The rules arm is primary. Passing only with the prediction table indicates
dependence on external computation in this setting. Report position
preference, stability under menu rotations, accuracy by outcome, success
under both label assignments and paired changes from rules to table.
Compare joint success to uniform probe selection with the same updater
(one third of the paired update rate). A deterministic solver that picks
a disagreement and filters predictions should pass every test.

Also compare selection and decisive paired updates descriptively with the
archived study 36 calls, repeating its score across the two assignments.
The wording, output space and available information changed together.
These comparisons cannot attribute causality to generation alone. In
this nested family success on a decisive test always favors the broader
pattern. Swapping labels addresses positional shortcuts but does not
remove this structural cue. The 96 blocks, two assignments and menu
rotations reuse evidence and are dependent. These data do not establish
general scientific reasoning or performance on unseen task families.
