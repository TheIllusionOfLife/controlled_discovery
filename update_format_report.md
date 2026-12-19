# Removing the menu made the answer stable and unresponsive to evidence

When A moved away from the first line, Gemma 4 26B chose the first
line **148/276** times and A **82/276** times. Asking for a hypothesis
name with no printed menu yielded **X alone on all 138 calls** with
conflict summaries. None of the three formats solved even one pair
of opposite summaries. The [prespecified criterion](update_format_protocol.md)
failed.

## Letter or position?

[Study 41](contradiction_report.md) found 138 consecutive A answers.
The same letter was also first in the printed menu and in the list of
allowed outputs. We retained the five conflict summaries and seeds,
rotated the mapping between letters and meanings, then rotated the
printed lines independently. There were 46 combinations of seed and
summary, each with nine menus.

| First letter printed | Chose A | Chose B | Chose C |
|---|---:|---:|---:|
| A | 138 | 0 | 0 |
| B | 48 | 90 | 0 |
| C | 34 | 46 | 58 |

All 138 unchanged requests reproduced the original answers. When A
was elsewhere, the first option accounted for 53.62%, A for 29.71%
and the remaining option for 16.67%. Rotating only the allowed output
list changed zero of 92 responses on a fixed menu. This checks the
supplied list order. We do not know how the runtime used that order.

For example, neither observation ruled out a hypothesis. Gemma
[correctly selected A for both](evidence/format42/learn.jsonl#L2).
Moving B to the top while leaving all letter meanings unchanged led
it to [select B for X alone](evidence/format42/learn.jsonl#L6).
With C first, it [still chose B](evidence/format42/learn.jsonl#L4).

An additional [audit](evidence/format42/audit.json) groups the same
requests into triples, varying one property at a time. The surviving
set stayed constant in 20/138 triples when moving the lines and 48/138
when relabeling options without moving the meanings. Both changes
affected choices. The counts describe these layouts only.

## Can the answer track a reversal?

If the first judgment excludes neither hypothesis and the second
excludes X, Y alone should remain. Reversing the second judgment to
exclude Y should leave X alone. Require both answers under the same
layout. Eight seeds have this pair. For example, Gemma responded
X alone when the second judgment [excluded X](evidence/format42/learn.jsonl#L31)
and when it [excluded Y](evidence/format42/learn.jsonl#L50).

| Format on supplied summaries | Same meaning across all layouts | Individual answers correct | Both branches correct |
|---|---:|---:|---:|
| Letter menu | 0/46 | 153/414 | 0/72 |
| Printed names without letters | 17/46 | 64/138 | 0/24 |
| Names without a printed menu | 46/46 | 51/138 | 0/24 |

The letter condition has nine layouts. With names printed we rotate
three lines. Without a menu we rotate the three permitted output
strings, leaving the visible prompt unchanged. All conditions use
constrained decoding. Repeated answers under the last condition show
stability to that particular change. They provide no evidence that
the model can combine the judgments.

We also reconnected each response to the original histories using
Gemma's archived conflict judgments, including mistakes. Each final
layout covers 16 informative pairs and 16 ambiguous and 32 decisive
controls, crossed with nine intermediate layouts. A redundant second
measurement should preserve the first surviving set.

| Format | Both branches correct | Preserve decisive evidence | Keep both when ambiguous |
|---|---:|---:|---:|
| Letter menu | 0/1,296 | 1,206/2,592 | 288/1,296 |
| Printed names | 0/432 | 516/864 | 144/432 |
| Names without a menu | 0/432 | 432/864 | 0/432 |

We required at least 80% on the supplied reversal pairs, a ten-point
gain over letters and no loss on either control using archived
judgments. The name-only condition missed both pair requirements and
lost every ambiguous control.

## Giving the model the original observations

Here the prompt contains the two prediction tables and observations
without any intermediate judgment. The comparison uses study 41's
archived letter answers and new name answers on the same 80 histories.

| Format on raw observations | Consistent histories | Both branches correct | Preserve decisive | Keep both |
|---|---:|---:|---:|---:|
| Archived letters | 16/80 | 9/48 (18.75%) | 43/96 | 38/48 |
| Names without a menu | 79/80 | 3/48 (6.25%) | 60/96 | 0/48 |

The three successful name pairs are one logical display and direction
repeated over decoding lists. Three responses on [one history](evidence/format42/learn.jsonl#L969-L971)
hit the 12-token limit. We counted them as invalid even though each
contained X alone followed by whitespace. Y was correct. The other
237 raw answers were X alone 171 times and Y alone 66 times.

## Exploratory test of the joint answer

After observing zero responses of 両方, we [specified a follow-up](https://github.com/TheIllusionOfLife/open_world_discovery/commit/3122e952923e5e57ac911e9129e65181c9418500)
that changed only that allowed output string from 両方 (both) to XとY
(X and Y). The visible prompt was identical. The [378 requests](evidence/format42/both.jsonl)
used 36,018 input and 2,856 output tokens. The server disconnected
after four responses. A local server with the same pinned profile
finished the run. The four saved records matched the final log byte
for byte. The same three raw requests reached the cap.

* On summaries, 57/138 answers changed. All 33 summaries reporting no
  contradiction now kept both hypotheses. All 24 excluding Y on the
  second observation also kept both, incorrectly. The other 81 answers
  were X alone. Paired success stayed at 0/24.
* On raw histories, 11/240 answers changed. Correctly retaining both
  improved from 0/48 to 9/48. Preserving a decisive first observation
  stayed at 60/96. Paired success stayed at 3/48.

The [follow-up](evidence/format42/both.json) shows sensitivity to the
allowed answer strings. Replacing the joint label also makes it share
a prefix with X alone. The comparison cannot separate token-level
effects from interpretation of the labels.

A next test could ask one binary question per hypothesis about whether
any observation rules it out. Reverse the question polarity and balance
the yes and no labels. Count both-rejected responses as failures and
compare with the same paired and redundant histories. This would
measure whether the model can use evidence when it never has to
produce the joint label.

## Evidence and limits

We [fixed the protocol and runner](https://github.com/TheIllusionOfLife/open_world_discovery/commit/b08e0d7a8047356640259c2edb43bf8c4c57bc73)
before inference. The [primary transcript](evidence/format42/learn.jsonl)
contains 782 summary and 240 raw requests, with 96,778 input and
5,747 output tokens. The largest combined count was 113 tokens in a
2,048-token window. Of 1,022 calls, 1,019 stopped normally. We sealed
the [decoded answers](evidence/format42/learn.json) before
[scoring](evidence/format42/transfer.json). The
[independent audit](update_format_audit.py) derives survivors from
printed predictions and reconstructs the archived judgments.

There are only five summary texts. Seeds, menu rotations and reused
histories yield dependent measurements. The raw comparison changes
the instruction, visible menu and allowed strings together. These
results describe a fixed model on supplied binary predictions. The
tests cover one update, with no autonomous experiment choice or
open-world learning.

## Reproduce offline

```sh
set -eo pipefail
root=evidence/format42
uv run python update_format.py learn "$root" --replay | diff - "$root/learn.json"
uv run python update_format.py transfer "$root" | diff - "$root/transfer.json"
uv run python update_format_audit.py "$root" | diff - "$root/audit.json"
uv run python update_both.py "$root" --replay | diff - "$root/both.json"
```

For new inference, use the pinned local Gemma 4 26B profile on port
18473 or pass `--port` to the inference commands. The follow-up always
uses the checked-in primary requests. To resume either inference in a
fresh directory, add `--resume path/to/partial.jsonl`.

```sh
set -eo pipefail
root=$(mktemp -d)
uv run python update_format.py learn "$root" > "$root/learn.json"
uv run python update_format.py transfer "$root" > "$root/transfer.json"
uv run python update_format_audit.py "$root" > "$root/audit.json"
uv run python update_both.py "$root" > "$root/both.json"
```
