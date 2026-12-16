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
