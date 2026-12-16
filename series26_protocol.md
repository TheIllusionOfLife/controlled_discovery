# Gemma 4 26B Ollama series

Use the model digest and runtime of [the paired pilot](replication_protocol.md)
for all new runs. Original entry points retain their E4B settings. Run each
study once, retaining every response. Stop and disclose any incomplete run.
Replay verifies every request including model digest, runtime, seed and prompt.
Intervals describe variation over paired blocks conditional on this model,
decoder and task generator. The series is exploratory. Each study keeps
its own gate and we make no pooled significance claim.

## Method discovery

Repeat [the original protocol](discovery_protocol.md) with only the model
profile changed. Keep all 48 blocks, 144 requests, two probes and the original
joint decision rule. Report the paired 26B minus E4B difference in verified
accuracy and in verified minus blind accuracy as secondary descriptions.
Reuse of these published blocks tests replication on known stimuli only.

A Metal out-of-memory failure interrupted discovery after 74 completed
calls. For an infrastructure interruption with no response, pass
`--resume path/to/partial.jsonl` and a new output path. Replay the completed
prefix in order, verifying each request, then resume at the first missing
call with its original seed. Preserve and disclose all interruptions.
Never skip or redraw a completed response.

## Retention over three and six episodes

Repeat [growth](growth_protocol.md) and [longitudinal](longitudinal_protocol.md)
on their original, distinct 24 and 48 blocks. Preserve the proposal streams,
promotion rule, complete three- and six-episode trajectories and original
decision thresholds. Keep the trials separate. The six-episode primary
comparison is change from episode three to six. Compare final revision
with the selected and random streams. Also integrate over all random
proposal sequences conditional on each new initial method with the existing
[exact search control](search_control.py). This secondary comparison
assesses sensitivity to the single sampled random trajectory.

## Independent practice and exchange

Repeat the [peer protocol](peers_protocol.md) unchanged on its 24 paired
blocks. Compare mutual exchange over rounds two and three with matched
practice and serial private updating at the same logical proposal budget.
Keep the final one-way comparison separate. Count deduplicated requests
and all logical uses. Check that mutual and one-way focal checkpoints
coincide through round two. Report the result regardless of other studies.
