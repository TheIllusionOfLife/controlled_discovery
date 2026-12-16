# Can different experience produce complementary lab methods?

This first Phase 2 study isolates acquisition. Use the [26B Ollama
profile and recovery rules](series26_protocol.md). Freeze the design
before model inference. No external sources, training updates, selection
or test feedback. Distinguish learned choice of a supplied diagnostic
from invention of a procedure or general scientific reasoning.

## Apparatus

A lab contains four devices. The binary output is a fixed bit flipped
when the switch is on, the device is responsive, and the time is a
multiple of the period (2 or 4). Predict which device would change if
switched at time 2. Score the device identity exactly. The program gets
anonymous lists of devices with changed (+) and unchanged (−) readings
for each of four paired diagnostic tests. The interpreter computes these
comparisons. The model chooses one of eight tests, e.g. C−. Ties go to
the lowest index. The program is the only persistent memory.

- Intervention labs have one responsive device and a common period of
  two. The relevant sensor contrasts switch states at time zero.
- Recurrence labs have four responsive devices. Exactly one has period
  two. The relevant sensor compares a binary square-wave clock at times
  zero and two. A match identifies the period-two device.
- In each field, the other field's diagnostic is unavailable and a
  nuisance signal takes its place. Two additional signals are irrelevant.
  Use exactly the same displayed tables in both fields. Two columns have
  one change, two have one match. Each of the four possible singleton
  positions occurs once per column in every packet of four. Some answers
  may coincide. The correct switch and clock columns are always distinct.
  All 24 permutations of sensor roles occur once, blocks 25008–25031.
- In a future joint lab both instruments operate. Each combination of
  responsive or unresponsive and period two or four occurs once. Use
  all 24 device permutations to audit the generator. Either correct
  test alone has 50% accuracy. The intersection uniquely identifies the
  answer. No joint task is given to either specialist in this study.

## Intervention

Two episodes of four labeled labs per field. Before the second packet
show only the first rule. With the same anonymous tables run two controls,
one common unlabeled starting rule and separate two-episode histories
with answers rotated one row within each packet. Match inference seed
and shuffled JSON enumeration within episode and block. Randomize call
order. Use greedy decoding, context 4096, output cap 32, thinking off.
Preserve all 216 calls. Reject incomplete or out-of-language outputs.

Freeze all histories before generating 32 new labs per field per block.
Deny repeated displayed tables across practice and evaluation within a
block. Test all methods alone on the same evaluation tables. Also report
the first trained rule. A learner can succeed in a single packet and
the blind control has fewer calls. The rotated control matches calls.

## Decision

For **each** field require at least 70% accuracy and at least ten points
of advantage over the opposite specialist, the blind rule and the
rotated-feedback learner, each with a positive lower paired 95% t bound.
Report sign tests without ties. Treat the 24 blocks as units. The large
threshold demands a clear signal on this engineered identification task.
Only a joint pass warrants a composition experiment. Carry all paired
histories forward, including failures. Use new lab instances for every
subsequent test. Report this exploratory result as conditional on the
instrumentation and finite program language.
