# Method discovery • 2026-12-14

This is the first of three exploratory studies after PR #1. All three use the same model digest, interpreter and scoring rules. New task panels use distinct block identifiers. Complete the three experiments regardless of outcomes. Keep primary comparisons separate. No interim tuning, selective reruns or substitutions of held-out panels.

## What the computer supplies

For each probe, count unordered pairs of surviving candidate laws for each target. Group them by whether the two laws disagree on the probe and whether they disagree on that target. Sum across targets, giving four integer readings. The model gets those readings under anonymous names. The mapping changes by block and stays fixed within each trajectory. Each consecutive set of 24 blocks covers every permutation once. It never receives the true law, target answers, the definition of a reading or a suggested formula. This limits the question to inducing a linear ranking from evidence. We engineer the representation and the executor.

Use local Gemma 4 E4B with a JSON grammar for four integer weights from −3 through 3. Reject malformed responses. The executor maximizes the dot product at each step, breaking ties by first available. Training gives two synthetic menus of eight probes per packet. A reward is the number of correct target predictions after one probe, summed over eight possible true laws and eight targets using majority voting. Test performance uses two adaptive experiments. No feedback from a test ever reaches a learner.

## First study

Use blocks 1200–1247. Randomize call order within block and match inference seed. Train one policy per condition on threshold tasks with accurate rewards, rewards cyclically shifted within each menu, or no rewards. Preserve every response. After freezing all policies, use 16 fresh tasks per block, half switches and half Hamming balls. Score all eight possible true laws uniformly under the original majority decoder. Report both families separately. Hold the display order and task instances fixed across arms.

The primary comparison is mean accuracy with real feedback minus blind, paired across blocks. Require at least two percentage points, a positive lower endpoint of the approximate paired 95% t interval, and positive mean improvement in both families. Require the same overall margin and interval against scrambled outcomes to attribute a gain to correct feedback. Report exact two-sided sign tests ignoring ties. Blocks, never tasks or possible laws, are the units. The intervals describe variation over these engineered blocks, with balanced feature assignments, not a population of independently operated scientists.

Mechanism checks include first available, maximum split entropy, a one-step target-accuracy planner with richer access, and real policies with shuffled candidate-to-target associations at selection only. Also count how often both choices are correct in a paired diagnostic where two equally balanced probes swap which one settles the targets. Only call the result target-sensitive if the real policies beat shuffled associations and at least half solve both choices. Treat results as exploratory, including if all criteria pass. A learned linear rule is a system-level artifact with no weight update.
