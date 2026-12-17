# Did two specialists become a better independent researcher?

[Protocol](composition_protocol.md) · [New calls](evidence/composition26.jsonl) · [Programs and paired results](evidence/composition26.json) · [Specialist acquisition](specialties_report.md)

**The model failed to combine two useful tests.** An automatic
intersection of their predictions achieved 98.09% on new joint labs.
The program the model wrote after receiving both tests achieved 21.01%.
Sequential practice produced the same two retained tests in all 48
directions. This experiment therefore cannot attribute any improvement
to the independent origin of a rule.

## Unaided prediction

Each direction starts with one of two separately trained specialists.
The final caller sees two labeled joint labs, a list of earlier test
names and the allowed operations. It returns a single executable program.
That program runs without help on 24 new labs per block. Each correct
component by itself leaves two of four devices possible. The interaction
of responsiveness and period was engineered into the simulator.

| Input or baseline | Accuracy | Exchange minus comparison in points (paired 95% interval) | Sign p |
|---|---:|---:|---:|
| Two independent methods | 21.01% | — | — |
| Same exposures sequentially | 21.01% | 0.00 (0.00 to 0.00) | All tied |
| Partner given rotated labels | 24.05% | −3.04 (−7.95 to +1.87) | .454 |
| Own method and final proposal | 23.18% | −2.17 (−7.57 to +3.23) | .804 |
| Better original method, in hindsight | 50.00% | −28.99 (−37.61 to −20.37) | <.001 |
| Mechanical intersection | 98.09% | −77.08 (−87.38 to −66.78) | <.001 |

The reported unit is a block, averaging both directions before inference
over the 24 blocks. The exchange programs starting with intervention
scored 23.78%, those starting with recurrence 18.23%. Neither the
combination nor social criterion passed. The model added no advantage
over the automatic operator. Choosing that operator in advance uses
knowledge of the task designer. The 98.09% result is a check on what the
two artifacts contain, and cannot demonstrate autonomous composition.

### Why the private comparison tied

The sequential learner retained its initial method, carried it into the
other field, then learned from the same two packets available to the
independent partner. Both conditions ended with identical rule pairs in
every direction. With provenance hidden, the final requests were therefore
identical, including seeds, and shared responses by design. The zero-width
interval describes this deterministic collision. It cannot establish
equivalence of social and solo learning more generally. The rotated-label
condition had the same pair as exchange in 8 directions.

## Exploratory checks after inference

The model chose an intersection in 30 of 48 directions, yet used the
correct pair of signed sensor names in that intersection only twice.
It returned `A+&B+` in 22 directions despite the changing sensor roles.
The same kind of positional preference appeared in raw acquisition.
This frequency alone cannot distinguish a decoding prior from difficulty
interpreting the tables.

How ambiguous were the two demonstrations? Enumerating all 80 syntactic
forms after removing reversed duplicates of commutative operations
left a unique best fit in 2 of 24 blocks, with 6.38 tied best forms
on average. Choosing uniformly among best fits gives **60.04%** expected
accuracy. Restricting that search to the two received tests and their
three combinations gives **85.68%**, with a unique best fit in 13 of
24 blocks. This diagnostic uses only demonstration accuracy to rank
programs. These comparisons were added after seeing the outcome. The
sequential learner had the same search space and would benefit equally.

## Research decision

Pause the model-diversity, dialogue and generation studies in the proposed
sequence. A better next control would vary how much information the
partner has that the single learner cannot independently reconstruct at
the same budget. First test for a difference in the retained rules. Use
fresh blocks and compare assisted composition from these rules against
the same interpreter with private rules. Keep the interpreter identical
and the final test inaccessible. This would separate the value of the
partner's experience from the value of reducing the space of programs.
The open-world hypothesis remains untested.

## Reproduction

The four acquisition calls per exchange or private trajectory include
reused [training records](evidence/readout26.jsonl). With the final call,
each arm has 240 logical uses over 48 directions, except own with 144.
Counting each use, exchange used 36,768 input tokens and 1,131 output
tokens. Private used 37,392 and 1,152. The 232 **new** physical calls
used 40,864 input tokens and 1,404 output tokens, including 96 for
sequential training. The private acquisition step had an extra previous
rule in context. Token budgets were capped equally, realized costs varied.
Use the pinned [26B profile](series26_protocol.md) and a new path without
`--replay` for fresh inference conditional on the archived specialists.

```sh
uv run python series26.py readout --replay evidence/readout26.jsonl | diff - evidence/readout26.json
uv run python series26.py composition --replay evidence/composition26.jsonl | diff - evidence/composition26.json
uv run python - <<'PY'
import json
from collections import Counter
from statistics import mean
from composition import PROGRAMS, accuracy, demos, test_labs
from specialties import oracle

histories = json.load(open("evidence/composition26.json"))["histories"]
forms = [p for p in PROGRAMS if len(p) == 2 or p[:2] < p[3:]]
for space in ("all", "received"):
    counts, scores, outputs = [], [], []
    for key, rows in histories.items():
        b = int(key)
        practice, test = demos(b), test_labs(b)
        for row in rows:
            x, y = sorted([row["first"], row["peer"]])
            subset = [x, y, x+"&"+y, x+"|"+y, x+"^"+y]
            assert set(subset) <= set(forms)
            options = forms if space == "all" else subset
            train = {w: accuracy(practice, w) for w in options}
            high = max(train.values())
            winners = [w for w in options if train[w] == high]
            counts.append(len(winners))
            scores.append(mean(accuracy(test, w) for w in winners))
            outputs.append(row["arms"]["exchange"]["program"])
    print(space, Counter(counts), mean(counts), mean(scores))
print(Counter(outputs))
print("Correct signed intersection", sum(
    len(p) == 5 and p[2] == "&" and {p[:2], p[3:]} == set(oracle(int(k)))
    for k, rows in histories.items() for r in rows for p in [r["arms"]["exchange"]["program"]]))
PY
```
