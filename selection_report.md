# Choosing between two procedures and declining both

[Protocol](selection_protocol.md) · [450 local responses](evidence/selection32/events.jsonl) · [Scored decisions](evidence/selection32/result.json) · [Audit](evidence/selection32/audit.json)

**Gemma chose the appropriate action on 36.11% of presentations.**
Matching separately elicited names reached 43.89%. Neither policy passed
the [decision criteria](selection_protocol.md#decision). Supplying correct
procedure names raised matching to 71.67%, yet the model still classified
29 of 30 restricted pair tasks as ordinary pair separation.

## The decision

Each of 20 new tables described four instruments and 19 strata. Across
five variable layouts we offered the same two methods together for the
first time. One was a verified formula Gemma had learned with coaching.
The other was a pair counter written by the researcher. Each table was
used three times.

* Predict two mineral states across all strata. Use the learned formula.
* Distinguish two randomly drawn strata by color. Use the counter.
* Predict just mineral one, or distinguish two strata drawn only from
  those containing mineral one. Decline both and keep the independent
  direct choice. Ten tables received each restriction.

Each objective on a table had a different best instrument. For example,
the counter treats every pair as eligible. Counting only mineral-bearing
strata changes the denominator and which pairs contribute. The saved
counter has no input for that restriction.

## Choosing the right action

| Policy | Predict both | All pairs | One mineral | Restricted pairs | Balanced |
|---|---:|---:|---:|---:|---:|
| Free choice | 40.00% | 28.33% | 43.33% | 36.67% | 36.11% |
| Match Gemma's names | 28.89% | 54.81% | 58.52% | 37.41% | 43.89% |
| Match supplied procedure names | 100% | 98.33% | 30.00% | 3.33% | 71.67% |
| Template keywords | 100% | 100% | 100% | 100% | 100% |

Balanced accuracy gives equal weight to the two supported goals and
declining, with each restriction contributing half of the last weight.
Free choice scored 65/180, with the action changing across display
orders in 57/60 contexts. Always declining would score 33.33% overall.
Matching gained 7.78 points over free choice, below the ten-point
criterion. It failed to reach 80% on any of the four objectives.

The keyword policy reads the objective sentence alone. It declines on
鉱物1 and detects unrestricted pairs through 二層 or 組. This shortcut
was known before inference. The eight templates make perfect routing
possible without reading a formula or observation. The supplied tags
and keyword policy are interventions by the researcher.

## Expected outcome of the chosen instrument

| Policy | Predict both | All pairs | One mineral | Restricted pairs |
|---|---:|---:|---:|---:|
| Direct choice | 67.50% | 75.44% | 61.05% | 76.51% |
| Free choice | 69.17% | 75.71% | 62.81% | 73.40% |
| Match Gemma's names | 68.27% | 77.02% | 62.03% | 75.42% |
| Match supplied procedure names | 71.71% | 78.25% | 62.81% | 75.47% |
| Known compatibility or keywords | 71.71% | 78.25% | 61.05% | 76.51% |
| Best instrument | 71.71% | 78.25% | 71.58% | 80.44% |

The two supported goals had 4.21 and 2.81 points of room above direct
choice, enough for the two-point requirement. Free choice gained 1.67
and 0.27 points. Matching gained 0.77 and 1.59. On restricted pairs
their losses were 3.10 and 1.08 points, both beyond the one-point limit.
Differences use unrounded scores.

A correct rejection preserves the direct answer, which was optimal on
only 4/20 restricted tasks. An inapplicable procedure can still improve
on a poor direct choice. For example, free choice improved single-mineral
prediction by 1.75 points despite declining on only 13/30 presentations.

## Why matching failed

Gemma correctly named the unrestricted task in 60/60 prediction and
59/60 pair presentations. It chose the residual category in 9/30
single-mineral and 1/30 restricted pair presentations. The corresponding
counts of contexts with an order change were 0/20, 1/20, 6/10 and 1/10.
For the formulas, just 6/15 learned names and 11/15 counter names were
correct. Every learned layout and four of five counter layouts changed
name at least once with display order.

**Post hoc check.** On restricted pairs the matcher fell back in 101 of
270 crossed combinations. Only nine followed an explicit "other" task
name. In 46 neither formula carried the requested label, and in 46 both
did. On single-mineral tasks the corresponding counts were 81, 46 and
31. A better fallback rate can therefore mask poor recognition of scope.
The 27 combinations per context reuse nine names, including six cached
across tasks. They are dependent observations.

| Layout | Free choice | Matched names | Supplied procedure names |
|---|---:|---:|---:|
| bcda | 33.33% | 32.10% | 69.44% |
| cbad | 36.11% | 40.43% | 72.22% |
| cdab | 44.44% | 51.85% | 72.22% |
| dabc | 36.11% | 45.99% | 69.44% |
| dcba | 30.56% | 49.07% | 75.00% |

Each row gives decision accuracy across twelve contexts. Layouts reuse
one model and the same two functions. This study changes the choice set,
glossary, tasks and runtime window from [study 31](matching_report.md).
A cross-study difference cannot isolate any one cause. There was no new
training or test of independently acquiring multiple methods.

A next experiment could hold words constant while changing the eligible
population or target. Ask Gemma to identify those two fields before
choosing a procedure. Compare with the frozen keyword rule on unseen
wording and measure direct choices separately after rejection.

## Run record

The [protocol and runner](https://github.com/TheIllusionOfLife/open_world_discovery/commit/e5ea8a3)
preceded inference. Gemma 4 26B returned valid answers on all 450 calls
in one run. The shared local Ollama server used 2,048 tokens of context.
The longest input was 397 tokens. Total usage was 136,409 input and
1,874 output tokens. A regression test during collection exposed mutable
panel objects shared between runs in one process. We removed the cache.
The new runner replays every original prompt and reproduces the same
scored output. The audit independently recomputes the four utilities.

From the repository root, replay without a model.

```sh
set -eo pipefail
root=evidence/selection32
uv run python selection.py "$root/events.jsonl" --replay | diff - "$root/result.json"
uv run python selection_audit.py "$root" | diff - "$root/audit.json"
```

For new inference, use the pinned local profile with a new destination.
After a transport failure, supply `--resume path/to/partial.jsonl` with a
fresh destination. Every completed request is checked before continuing.

```sh
root=$(mktemp -d)
uv run python selection.py "$root/events.jsonl" --port 18473 > "$root/result.json"
uv run python selection_audit.py "$root" > "$root/audit.json"
```
