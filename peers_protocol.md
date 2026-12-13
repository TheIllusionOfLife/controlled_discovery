# Does exchange with a separately developing peer accelerate transfer?

Use blocks 1392–1415, disjoint from discovery and growth. Reuse the three counterbalanced practice families, hidden transfer panel, common anonymous feature layout within a block, and strict local development selection from [the growth protocol](growth_protocol.md). There are 24 independent block seeds, with one complete cycle of feature permutations. Different experience here means separately generated tasks in the same family. There is no model heterogeneity. This experiment is exploratory regardless of earlier results.

## Conditions

Each round uses two proposals, each with two menus and eight development cases. A focal learner practices on packet X. The second proposal sees packet Y except in the matched arm. The learners use identical model weights and different sampling seeds. Only previously retained rules are exchanged. No test access, shared transcripts, weight changes or concurrent knowledge of the other learner's current proposal.

- **Mutual** gives the two learners separate histories, including separate validation cases. Starting in round two they exchange previous rules in both directions before updating.
- **Matched** uses the same interaction with duplicate practice and validation cases for both roles. This controls for the presence of advice while reducing unique evidence.
- **One-way** gives the focal learner advice from a separate peer that receives no reply. A difference from mutual is possible only at round three, after the peer has had a chance to respond to advice. Check the first two checkpoints for identity.
- **Private** gives one learner two successive private updates on X and Y, including both development gates. This matches total opportunities to learn and unique evidence, with the advantage of serial access. It has no social channel. The second private update is the checkpoint.

Run arms in seeded random order. Within a block and step, share identical calls with identical sampling seeds across counterfactual arms, recording the request key for each use. Preserve distinct state for each arm. Report logical and actual calls separately. Token counts can differ with context length. There are six logical calls per block and arm. Freeze all checkpoints before evaluating any of them in isolation.

## Decision

The primary outcome is mean held-out accuracy after rounds two and three, an early measure of performance over the two post-exchange opportunities at matched call counts. Require mutual to beat both matched and private by at least two percentage points, with positive lower endpoints of approximate paired 95% t intervals and positive final mean differences against both. Report final mutual minus one-way separately. Require the same two-point and interval test at the final checkpoint to attribute an advantage to reciprocal interaction. Report paired differences, sign tests, raw rules and family scores. These are exploratory criteria, with no claim of multiplicity-adjusted significance or acceleration beyond three rounds. A negative result cannot rule out benefits of richer advice or independently operated agents.
