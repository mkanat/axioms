# Reproduce the literal-width audit

Use the [earlier trajectory tables](../reproduce.md), including the
[original columns and offers](../../../mutual/columns/reproduce.md). The
additional disk use is 100 bytes per double tie.

```bash
set -e
a=ai/training/prose/opening/interior/live/rollout/width
t=tmp/symbols/prose/opening/interior/live/rollout/width
p=ai.training.prose.opening.interior.live.rollout.width
sha256sum -c "$a/plan.sha256"
sha256sum -c "$a/before.sha256"
python3 -m unittest "$p.test_width"
mkdir -p "$t"
for s in dev test
do
    python3 -m "$p.run" "$s" > "$t/$s-write.txt"
    sha256sum "$t/$s.table" > "$t/$s.frozen"
    python3 -m "$p.report" "$s" > "$t/$s-report.txt"
    sha256sum -c "$t/$s.frozen"
    cmp "$a/$s-write.txt" "$t/$s-write.txt"
    cmp "$a/$s-report.txt" "$t/$s-report.txt"
    sha256sum -c "$a/$s.sha256"
done
```

The [first stage](run.py) never consults the reference or any later cut. It
records each double tie as 25 unsigned four-byte little-endian integers. The
first five are request, paragraph, position, opening width and initial literal
width. Next are ten fields for each of Pair and the longest common prefix. These
record k, first return offset (six if absent), evidence class, the disputed
position of the earliest outside supporter and the six positions in G. The
evidence class is zero for an A witness, one for a matching first k+1 positions
from One by column alone, two for proven absence, three for unknown and four
outside the partial agreements.

The [second stage](report.py) checks one-step width growth at every observed
writing position through the horizon and checks novel sixes against the
separately generated exposure index. Only when all k positions matched does it
revisit the writer at the reached cut. These counts must match the earlier
reached-position report on every shared rule and every double tie's contribution
to the six-position totals. The [tests](test_width.py) also exhaust all
two-token inputs and three-token answers over four spellings for a small
invented collection.

- `visible` counts **all partial** agreements, indications that G would end at
  the disputed position, correct through that position or earlier End, six-real
  opportunities and exact whole replies, and cases reaching the dispute exactly.
  The last three counts restrict to a real next position, then loss of the
  original match and absence of the reply through this position. `first`
  requires the first partial agreement per article before checking any reference
  or length.
- `six` uses the original G choice on every initial double tie with six real
  positions available. `lost` means loss of all original W sites and `unseen`
  means the six themselves never appeared together in training. A name beginning
  `lost_` or `novel_` describes the **first** occurrence relative to the initial
  partial agreement. `timing` gives the full breakdown by k and the first two
  loss times. Zero means no loss.
- `cross` concerns one position after a correctly reached partial agreement.
  `all` includes terminal positions. `real` excludes them. `state_` conditions
  on the author's actual width. `real_` uses only the visible conditions or
  article and exposure screens. The paired changes compare the specified rule
  against the G word fixed at the original cut. The two literal alternatives
  from the previous experiment are kept separate. `old_d` uses the earliest
  outside supporter still on this particular branch. `one` consults every
  current maximum-width training observation.
