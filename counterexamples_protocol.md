# Does a counterexample help more when it targets my method?

Follow the [26B recording and interruption rules](series26_protocol.md).
Freeze this exploratory protocol before inference. The [previous peer
study](peers26_report.md) changed the focal method in only one of 24
blocks when a reciprocal reply was enabled. Here the only new communication
is a verified menu of probe outcomes. A separate scientist proposes a
ranking method. A fixed interpreter searches for cases where it beats
the recipient. The peer does not write a critique in natural language.

## Design

Use 48 new blocks 24072–24119, two complete cycles of channel permutations
and eight cycles of three-family orders. Each block has two focal learners
A and B. Each fits four weights to its own two menus from the first family
in the order, using a separate seed. A third independent call fits a peer
rule to two menus from the second family. For private practice, each focal
learner does that same second packet with its own weights in context.
Use the same decoding seed for all three second-packet calls. No weights
are updated inside the model.

Use 24 further menus, eight per practice family in one seeded order.
At each menu the fixed interpreter scores all eight probes by correct
majority predictions across eight targets and eight possible true laws.
Rank the menus by the reward of the reviewer's choice minus the reward
of the learner's choice. Send the first largest positive gap. If no win
exists, send the first menu where the learner misses an optimum. If
there is none, send the first menu. Keep every case in the analysis.
Count reviewer wins, interpreter fallbacks and unavailable examples.
An absolute advantage over self-practice could reflect reduced anchoring
of the independent reviewer.

| Arm | How the single menu is selected |
|---|---|
| Targeted | Independent reviewer's greatest verified win against this learner |
| Replay | Exactly the targeted menu for the other learner in the same block |
| Private | Same search using the learner's own second-packet revision |
| Maximum | Diagnostic using the best attainable reward in place of a reviewer |

Cross-swapping exactly preserves the distribution of delivered menus.
Replay can also expose a genuine weakness by chance. Each learner sees
its **own** weights and probe index on the delivered menu and the eight
readings with verified rewards. Omit the origin, the reviewer rule and
the other learner's choice. Ask for one new rule. Randomize update order
and match seeds within learner. Reuse identical seeded prompts. No
development selection, rejection or retry follows the update. The first
three arms have three logical inference steps per learner and equal
search and display budgets. Replay uses the other focal learner's already
available method. The maximum diagnostic saves the reviewer call. Log
actual requests, with their token usage, and pointers for each logical use.

## Checks and decisions

A design check used 24 separate blocks 24048–24071 and all 97 ranking
directions per block. Across these 2,328 cases, a 12-menu pool failed
to expose a loss 58 times, an 18-menu pool 16 times and a 24-menu pool
zero times. Use the last size. This checks availability of mistakes,
not the ability of a particular reviewer to find them.

Freeze every rule before constructing the 16 new switch and ball tasks
per block. Use [the original two-probe evaluator](discovery_protocol.md)
without further social assistance. Record the fraction of test menus
whose first probe changes from baseline and between arms, the frequency
of a failure on the delivered menu and whether the update fixes it.
Re-evaluating that same example is a diagnostic only.

The primary comparisons are the changes in held-out prediction accuracy
under targeting versus replay and versus private practice. Both start
at the same baseline within learner. Average both learners **within**
each block before computing means, paired approximate 95% t intervals
and two-sided exact sign tests without ties. Require a gain of at least
two percentage points with a positive lower endpoint against each control
and against the initial method, plus positive baseline gains in both test
families. Also report the comparison to maximum as a secondary check on
the added value of a learned reviewer. Require the same margin and lower
bound against maximum before claiming that extra value. No multiplicity
adjustment or extrapolation to external collaborators. Keep the field
test pending unless both primary controls and baseline criteria pass.

### Reproduce the design check

The size check used the unshuffled prefixes below. The main search
shuffles the complete 24-menu pool once per block to break ties.

```sh
uv run python - <<'PY'
from counterexamples import probe
from discovery import practice, PROBES, reward
from experience import representatives
from collections import Counter
missed = Counter()
for b in range(24048, 24072):
    menus = [practice(b, i % 3, 10 + i // 3) for i in range(24)]
    rows = [[reward(t.laws, k) for k in PROBES] for t in menus]
    for w in representatives(b):
        loss = [max(v) - v[probe(b, t, w)] for v, t in zip(rows, menus, strict=True)]
        for n in (12, 18, 24):
            missed[n] += int(max(loss[:n]) == 0)
print(dict(missed))
PY
```
