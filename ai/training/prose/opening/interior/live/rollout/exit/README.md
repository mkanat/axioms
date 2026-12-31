# Use a different writer at just one position

At a [shared prefix boundary](../README.md) the opening column vote recovered
more next positions on development than either old proposal. This follow-up
gives the same writer one turn on otherwise identical procedures. It asks
whether that local advantage survives to the following position.

## A single intervention

Start with the alignment proposal from
[Pair](../../../mutual/columns/README.md). Its first k positions also appear in
an outside literal offer, with k between one and five. Take those k positions.
Ask the original [opening column writer](../../../../plan.md) for **one** word
or End. Then resume Pair, taking the agreed prefix when available and six
positions otherwise. Compare intervening one position earlier or later. Compare
asking the ordinary Pair or One by column for that single position or keeping
the original alignment word. Each rule sees only the text already written.

The [plan](plan.md) followed the earlier development result. Compare exact runs
**through k+2 or an earlier End** so the measured positions are identical across
procedures on a prompt. The initial k comes from the votes. Never require
reaching the intervention correctly to enter the comparison.

## Development

| Choice at a single position                | Through k+1, of 73,250 | Through k+2, of 73,250 | Exact six, of 68,691 |
| ------------------------------------------ | ---------------------: | ---------------------: | -------------------: |
| Opening by column, one earlier             |                  1,942 |                    810 |                  188 |
| **Opening by column, at the boundary**     |                  2,314 |                    830 |                  183 |
| Opening by column, one later               |                  1,969 |                    794 |                  166 |
| At the boundary, keep the old word         |                  1,969 |                    758 |                  171 |
| At the boundary, fresh Pair                |                  1,914 |                    770 |                  190 |
| At the boundary, One by column             |                  2,159 |                    779 |                  152 |
| No intervention, take six each time        |                  1,969 |                    816 |                  179 |
| No intervention, take agreed prefix or six |                  1,914 |                    790 |                  188 |

One position later the advantage over keeping the old word had shrunk from 345
to 72 exact runs, with 302 gains and 230 losses. Against intervening earlier the
count was 399 gains and 379 losses. Against intervening later it was 331 gains
and 295 losses. At six the best timing among these three was the earlier one.

The exact-boundary comparison is fragile. At the first partial agreement per
article it gave 301 exact runs through k+2 to 312 for intervening earlier.
Excluding paragraphs shared with training or containing a common 32-position
run, the boundary gave 785 to 784 for simply taking six. For the 31,770 cases
with 2 ≤ k ≤ 4, where all three timings followed some of the original words and
remained inside the six-position proposal, the counts were 280 earlier, 284 at
the boundary and 261 later. Using the longest common prefix instead of Pair gave
755, 784 and 781 over 72,400 partial agreements.

These results offer little reason to assume a universal best point to reopen. In
particular the immediate effect of a change gives an incomplete account of what
happens once the writer uses its own words.

## Reproduction

Use the [earlier ledgers](../reproduce.md). The same
[exact path argument](../plan.md) holds up to the first difference from the
author's words. The scorer checks each earlier count for reaching the boundary
or the preceding position, and the two original policies at six, twelve and 24
positions. For the [sample](../audit.py) restricted to partial agreements, the
[audit](audit.py) compares all fourteen variants with separately generated
drafts. On development all [532 drafts](dev-audit.txt) matched the exact run
counts.

```bash
set -e
a=ai/training/prose/opening/interior/live/rollout/exit
p=ai.training.prose.opening.interior.live.rollout.exit
sha256sum -c "$a/plan.sha256"
sha256sum -c "$a/before.sha256"
python3 -m unittest "$p.test_exit"
for s in dev test
do
    python3 -m "$p.report" "$s" > "$a/$s-report.txt"
    python3 -m "$p.audit" "$s" > "$a/$s-audit.txt"
    sha256sum -c "$a/$s.sha256"
done
```

In the [report](dev-report.txt), `through_choice` counts exact runs up to and
including the intervening position or an earlier End. This position itself
depends on timing. `through_k1` and `through_k2` use the same horizon across
schedules. For each row the paired columns report gains and losses and net
article signs for replacing **that row** by `at_opening_col`. `first` means
first qualifying partial agreement per article for that kind of vote. `middle`
restricts to the three central lengths of agreement.
