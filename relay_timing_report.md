# Test concentrated and distributed sharing when researchers can duplicate probes

[Protocol](relay_timing_protocol.md) · [Results](evidence/relay_timing.json) · [Recorded calls](evidence/relay_timing.jsonl)

Across 972 dependent layouts, independent plans left 24 histories unresolved, early sharing eight and distributed sharing none. Expected prediction reached 99.38%, 99.79% and 100% respectively. On the 216 ambiguous layouts these were 97.22%, 99.07% and 100%. The spread gain over early was only 0.93 points, below two. Repeated failed probes totaled 1032, 830 and 870. Sharing broadly also gave more same-plan collisions (338 versus 324 early). Both decision criteria therefore fail. A separate enumeration decoded the 186 requests and reproduced all counts.

The 100% result depends on a program pooling exact checks. Simply assigning two distinct probes also guarantees it. The experiment isolates where information is delivered under resets and says little about unrestricted social interaction. This sensor family has exhausted its useful headroom.

## Review of the series

Across #50–#58 and this study, the strongest contrast is between preserving evidence and forwarding a guessed field. The checked archive exploits the known hypothesis space, and raw records were almost as useful after turnover. Copying the field can propagate errors even with a correct calibration. Selective use on a replacement device still required explicit external filtering to pass our screen. These results concern one small model family, a three-field choice and bounded memory. No autonomous discovery or general social advantage follows.

For a subsequent experiment use a new rule family where a first discovery changes which instruments are available. Before inference require at least five points of room over a fixed division of labor, random search and independent aggregation. Then cross evidence retention with heterogeneous learners and compare live exchange against replay at equal total cost. Keep the original solo endpoint and a separate group score. Do not scale this saturated grid.

## Reproduce

From the repository root run `uv run python relay_timing.py evidence/relay_timing.jsonl | diff - evidence/relay_timing.json`. For new local inference use a fresh path with `uv run python relay_timing.py runs/relay_timing-new.jsonl --live` on the pinned Ollama runtime at 127.0.0.1 port 18476. Replay checks recorded decisions without rerunning the model.
