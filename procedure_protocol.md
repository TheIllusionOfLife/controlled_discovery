# Procedure induction · 14 December 2026

The direct-choice calibration failed. This independent exploratory study changes the interface. Can a fixed model infer a portable scoring rule from feedback, and does a suggestion from a complementary history help? The researcher supplies counts and executes the rule. The model never receives a menu of candidate formulas, the hidden objective function or test feedback.

## Intervention

Run 12 paired blocks, each a new sampling seed and presentation shuffle. Alternate the side seen by the focal learner across blocks. Given equally likely surviving laws, x predict zero and y predict one. Generate practice records for two, four and six laws. Packet X covers one side of the count range including equality, packet Y its mirror. Each reward is the mean number of hypotheses eliminated by a probe over every possible true law. These engineered histories are complementary, not draws from a natural population. They repeat the same count supports across blocks. This tests communication of complementary evidence.

Use two calls per arm with paired seeds and randomized arm order. A private reflection or a peer writes a short suggestion. The learner sees that suggestion and its own evidence and emits one score expression to maximize. No model changes or retries. The prompt, arithmetic grammar and token limits are common across conditions.

| Arm | First call sees | Second call sees in addition to suggestion |
|---|---|---|
| blind | X and Y without rewards | X and Y without rewards |
| solo | X and Y with rewards | X and Y with rewards |
| shared | X with rewards | X with rewards |
| independent | Y with rewards | X with rewards |

Blind versus solo measures access to verified outcomes. Shared versus independent changes only the evidence behind the advice. Independent versus solo compares a divided history with pooled data under matched call counts. A single suggestion does not establish dialogue effects. Report actual tokens separately.

## Scoring

Freeze all proposals before generating any transfer task. Execute only bounded arithmetic over x, y and one-digit integer literals with addition, subtraction, multiplication, negation, abs, min and max. Invalid proposals get a constant score, equivalent to first available choice. Report validity and keep all trajectories. Break ties by displayed order. Use the v1 decoder with two adaptive probes and eight unseen target predictions. For each block use 64 new tasks, half quadratic Boolean functions and half modular thresholds, each with eight possible laws. Report per-family accuracy. Compute first-available and balanced reference results separately. An authored balanced rule checks the evaluator and never enters learning prompts.

Primary diagnostic is paired improvement in summed expected information gain in bits, solo minus blind. Downstream outcome is paired change in predictive accuracy. Report all contrasts by block with sample SD and two-sided exact sign tests dropping ties. Treat 12 paired trajectories as the units, never the 768 tasks. For a follow-up on independent acquisition require at least 0.05 bit gain, at least nine positive blocks, and positive mean accuracy change. Treat the social contrasts as secondary. Require the same criteria over both shared history and pooled private practice before prioritizing the social explanation. These are exploratory thresholds. A successful result would motivate independent replication. Effects describe a system with an arithmetic interpreter and do not imply changes to the base model.
