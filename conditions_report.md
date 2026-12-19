# Reading scope one field at a time improved procedure selection

[Protocol](conditions_protocol.md) · [Responses](evidence/conditions33/events.jsonl) · [Scores](evidence/conditions33/result.json) · [Paired audit](evidence/conditions33/audit.json)

**Separate extraction reached 91.88% correct decisions, compared with
61.25% for a single classification and 34.17% for free choice.** The
improvement cleared the predeclared ten-point margin over both controls.
The separate requirement of 80% correct on every goal failed. When all
strata were eligible for pair separation, extraction chose the right
procedure only 67.50% of the time.

## What changed

The [previous task](selection_report.md) had a shortcut. Mentioning
mineral one identified both restricted tasks. Here each table appeared
with eight instructions using exactly the same phrases. For example,
these two lines exchange which population is eligible.

* 識別率の母集団：全地層を採用、含有層のみを除外。
* 識別率の母集団：含有層のみを採用、全地層を除外。

If the requested metric is pair separation, this change makes the
saved pair counter inapplicable. If the metric is prediction, the
population setting should have no effect. We also varied whether to
predict both minerals or only mineral one. Five formula layouts each
had two fresh tables, one per instruction style. In the second style
the exclusion comes first.

Gemma 4 26B chose an instrument independently as a shared fallback.
In free choice it saw a learned prediction formula, an authored pair
counter and the option to keep its own answer. In flat classification
it labeled the whole task prediction, separation or other. For field
extraction it identified the selected metric, mineral target and
population in three separate contexts. In both classification policies
a supplied program converted answers into actions. The program already
knew the conditions under which each procedure applied.

## Correct use or rejection

| Policy | Both minerals | All pairs | One mineral | Restricted pairs | Four goals equally | Three actions equally |
|---|---:|---:|---:|---:|---:|---:|
| Free choice | 36.67% | 21.67% | 38.33% | 40.00% | 34.17% | 32.50% |
| Flat classification | 98.33% | 98.33% | 48.33% | 0% | 61.25% | 73.61% |
| Field extraction | 100% | 67.50% | 100% | 100% | 91.88% | 89.17% |
| Frozen keywords | 0% | 0% | 100% | 100% | 50% | 33.33% |
| Template parser | 100% | 100% | 100% | 100% | 100% | 100% |

The primary average counts both restrictions separately. The last
column uses the weighting from study 32, where declining receives one
third of the total. Unrounded four-goal gains were 30.625 percentage
points over flat classification and 57.708 points over free choice.
The keyword rule always declined. A hand-written parser reading the
adoption marker was perfect by construction.

## What happened when only one condition changed?

Each cell below gives the fraction of matched pairs with **both** actions
correct, averaging over fixed answer orders. The last three rows require
the same action on both sides.

| Changed setting | Pairs | Free choice | Flat | Fields |
|---|---:|---:|---:|---:|
| Prediction target during prediction | 20 | 1.67% | 46.67% | 100% |
| Population during separation | 20 | 0% | 0% | 67.50% |
| Metric, different actions needed | 30 | 0% | 48.89% | 78.33% |
| Metric, decline both ways | 10 | 36.67% | 0% | 100% |
| Unused population during prediction | 20 | 33.33% | 71.67% | 100% |
| Unused target during separation | 20 | 28.33% | 48.33% | 80% |

A changed answer alone can be misleading. On switches of metric requiring
different actions, flat classification changed action in 89/90 comparisons
but was correct on both sides in only 44/90. Field extraction changed in
212/240 and was correct on both sides in 188/240. With only the unused
target changed the extracted action stayed the same in 148/160. With
only the unused population changed it stayed the same in 160/160.

## Where the errors arose

Gemma extracted the metric and target correctly in 160/160 presentations
each. It identified the population correctly in 143/160. Four population
errors occurred during prediction, when the program ignored that field.
All 13 remaining errors selected the restricted population for an
unrestricted pair task. Changing answer order changed the population
answer on 13/80 contexts. Free choice varied across its three display
orders on 80/80 contexts and flat classification on 22/80.

**Exploratory order breakdown.** On the same 20 all-pair prompts, Gemma
selected all strata in 8/20 when 全地層 was listed first and in 19/20
when it was listed last. On restricted pair prompts both orders were
correct in 20/20. The observations identify an order sensitivity here.
They do not establish a stable preference on new tasks.

| Layout | Free choice | Flat | Fields |
|---|---:|---:|---:|
| bcda | 29.17% | 60.42% | 90.63% |
| cbad | 33.33% | 60.42% | 90.63% |
| cdab | 35.42% | 60.42% | 93.75% |
| dabc | 37.50% | 62.50% | 90.63% |
| dcba | 35.42% | 62.50% | 93.75% |

Extraction reached 86.25% for adoption first and 97.50% for exclusion
first. The tables also differ across these two styles. The layout
variants implement equivalent functions. The three binary probes yield
eight crossed order combinations per context from six calls. These are
reused answers, not independent replications.

## Expected instrument utility

| Policy | Both minerals | All pairs | One mineral | Restricted pairs |
|---|---:|---:|---:|---:|
| Direct choice or keywords | 67.89% | 74.62% | 67.89% | 71.56% |
| Free choice | 70.53% | 74.58% | 68.16% | 72.24% |
| Flat classification | 74.52% | 76.98% | 67.54% | 75.10% |
| Field extraction | 74.74% | 76.68% | 67.89% | 71.56% |
| Known compatibility or parser | 74.74% | 77.02% | 67.89% | 71.56% |

Relative to direct choice, extraction gained 6.84 and 2.06 points on
the supported goals and preserved both restricted scores. Both supported
gains cleared two points, with 6.84 and 2.40 available. No model policy
passed the combined per-goal criteria. Flat classification took the
wrong action on every restricted pair presentation yet gained 3.54
points over direct choice there. An incompatible rule can outperform
a weak fallback without finding the optimal instrument.

## Interpretation and reproduction

The task explicitly states which value is adopted. The result supports
reading those declarations with an externally supplied decision rule.
It leaves open whether the model can infer unstated conditions, learn
the rule for combining fields or handle unstructured requests. A next
test could remove the selection markers and vary the wording of scope
while holding the available actions and inference budgets fixed.

The [frozen design](https://github.com/TheIllusionOfLife/open_world_discovery/commit/57ff709)
preceded all 1,040 valid calls on the shared local server. Maximum input
length was 498 tokens in a 2,048-token window. Excluding the shared 80
direct calls, extraction used 480 calls, flat classification 240 and
free choice 240. The run used 405,648 input and 5,221 output tokens.
There is no inference-efficiency claim.

Replay from the repository root without model inference.

```sh
set -eo pipefail
root=evidence/conditions33
uv run python conditions.py "$root/events.jsonl" --replay | diff - "$root/result.json"
uv run python conditions_audit.py "$root" | diff - "$root/audit.json"
```

For fresh inference use the pinned local profile with a new directory.
After a transport interruption use `--resume path/to/partial.jsonl`
and a fresh destination to verify and reuse the entire completed prefix.

```sh
root=$(mktemp -d)
uv run python conditions.py "$root/events.jsonl" --port 18473 > "$root/result.json"
uv run python conditions_audit.py "$root" > "$root/audit.json"
```
