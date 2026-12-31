# Once the name is back, what comes next?

In [this introduction](https://en.wikipedia.org/?curid=8898701) the writer saw
the first 27 tokens. Its six-position vote ended with `Goro`. The two positions
of the opening Collection let it complete the name with `Gutu`.

```text
given     Goro Gutu ( ) is a Aanaa in Oromia , Ethiopia .
          This district is named after Mount Goro Gutu , its tallest mountain .
          Part of
written   the East Hararghe Zone , Goro Gutu
then      is bordered on the south by
```

Could the writer get **past** the name? The literal combination `Goro Gutu is`
had never occurred in training introductions. Four out of six training rows
voted for the same following words after their own corresponding names. All six
words were right. Realigning on the literal suffix through `Gutu` suggested
`. before 9 march 1989 the`.

## Two tests

The [original experiment](../README.md) predicts that the opening X may return
in a later position. Here we use the **position after that return** as a fresh
origin. [The plan](plan.md) specifies what we tried after examining development,
including the cut and how to count a partial return. Other studies have used the
same 2023 Wikipedia test partition. These examples were selected after scoring.
We restore capitalization for readability and link to the
[source pages](../../corpus/README.md).

- **Observed.** After each eligible cut, if the author actually writes X
  immediately, supply those w positions. Only then ask for the next six. No
  change to the author's text. X's width is chosen before its return.
- **Generated.** Wherever Prefer uses Move, write the intervening words and all
  of X, continuing through X even if that crosses the six-token limit. Then
  write six more. Even a single wrong word on the way to the end of X loses all
  credit. There is no feedback. This is a test of how to finish the path that
  Move started. All methods have the same first part.

**Prior** uses the ordinary literal suffix through the supplied X for Observed.
For Generated it instead retains all the sites that voted to put X there. The
following words they suggest are read after their own full returns, regardless
of width.

**Again** moves the right origin of the original alignment to the end of the
intervening words. Choose new extensions of B and C with at least three training
pages and three different opening Collections showing an immediate return. Vote
among those returns on the following six tokens. Keep Prior if that comparison
cannot be made.

**Length** uses exactly the same new origins and fallback but also admits
training rows without a real return. Advance by the width of each training
opening, whatever is actually at that position. Real returns still help select
the origins in this control. **Keep** requires the real return but uses the
earlier B and C. All three vote on the whole reply. **Next** uses Keep's real
returns, choosing one position at a time and retaining only the sites in
agreement. It falls back to the column version of Prior.

## Held-out counts

Next counts the first token following X, including End. Two, three and six
require that many further real tokens. Full includes a shorter reply only with
the right End. Every column in Generated requires the writer to get through X
correctly too. All figures are counts of prompts.

| Test                                |   Next |    Two |  Three |    Six |   Full |
| ----------------------------------- | -----: | -----: | -----: | -----: | -----: |
| Observed requests                   |  2,889 |  2,732 |  2,650 |  2,486 |  2,889 |
| Prior, literal suffix               |    566 |    285 |    202 |    113 |    142 |
| Length                              |  1,212 |    659 |    499 |    259 |    434 |
| Again                               |  1,498 |    756 |    553 |    266 |    441 |
| Keep                                |  1,518 |    763 |    555 |    267 |    440 |
| Next                                |  1,619 |    835 |    592 |    271 |    440 |
| Generated requests                  | 18,988 | 17,203 | 16,773 | 15,698 | 18,988 |
| Literal suffix after writing X      |    976 |    592 |    438 |    277 |    318 |
| First voter for the original return |  3,572 |  2,325 |  1,872 |    905 |  1,499 |
| Prior, all original voters          |  3,586 |  2,365 |  1,930 |  1,006 |  1,610 |
| Length                              |  3,385 |  2,225 |  1,835 |  1,004 |  1,600 |
| Again                               |  3,544 |  2,292 |  1,879 |  1,004 |  1,611 |
| Keep                                |  3,534 |  2,305 |  1,884 |  1,005 |  1,611 |
| Next                                |  3,626 |  2,409 |  1,945 |  1,012 |  1,615 |

**If the author supplied X**, Again gained 226 six-token replies and lost 73
against Prior. There were 212 pages ahead and 68 behind. Among the 1,840 cases
where both had support and six real words remained, Again got 223 versus 102. At
the first request per page Again got 224 versus 101 of 2,209.

Skipping a whole span already accounted for much of that gain. Requiring the
**identity** of the returning Collection in addition helped primarily on the
first position. It took Length's 1,212 to 1,498, yet the number right through
six went up by only seven (13 gains, six losses). Recomputing the origins gave
four gains and five losses against Keep. Changing the right origin can be
redundant here because the given return starts exactly at the old cut.

**If the writer supplied X**, only 4,316 of 18,988 paths reached it correctly,
including 3,446 of the 15,698 with six real positions to go. Reusing all the
original voters beat taking just the first by 101. Realigning gave **21 gains
and 23 losses** against these voters, with 12 pages ahead and nine behind.
Length and Again traded 17 wins apiece. At the first request per page Again and
Prior got 184 each out of 6,567. At the first request for each predicted start
and width they got 246 and 243 of 9,386.

## What was really new?

If the original vote already included three words after X, asking the voters
about those words again must give us the same answer. The six-token endpoint
always reaches at least one fresh decision. We also counted through just the
**first real position beyond both X and the original vote**. This gave 1,917 of
16,962 for Prior, 1,890 for Again and 1,949 for Next. Where the original vote
contained **no** following words, Again got 185 exact sixes, Prior 183 and
Length 186 of 4,999.

Among 1,045 Observed examples where the following Mass was a familiar alphabetic
word never observed **just after X**, the literal column found it 13 times.
Again got 350, Length 254 and Next 394. On the 947 with six real positions,
whole suffix got zero, Again 72 and Length 69. This checks novel adjacencies
against the same 310 million training positions as the writer. Each following
six can still come intact from a training row.

## Where the comparisons disagree

- [Mauritania](https://en.wikipedia.org/?curid=10159469), test row 7,388,
  cut 33. After writing `rugby world cup tournament . the mauritania`, Prior
  chose `played their first international in 1996`. Again recovered
  `national rugby team played their first`. Length recovered it too.
- [South San Francisco](https://en.wikipedia.org/?curid=4842151), test row
  1,062, cut 33 plus the supplied three-word X. The literal suffix already gave
  the correct `unified school district ( ssfusd )`. Again instead said
  `local school district .` and ended the paragraph.
- The [independent audit](checks/README.md) traces a tie that lost a fact in the
  opening paragraph of a handball article. Reversing ties changed **7,574** of
  the Generated replies. The aggregate advantage over Prior was still small and
  negative. The audit also checked all 44,129 requests across development and
  test against the original position tables, including the literal controls.

## Reproduce

Start with the [main study](../reproduce.md). The [writer](follow.cpp) uses only
the two supplied sets of requests, the training index and the earlier
observations. [Assessment](assess.py) joins by row and original cut and checks
the common control IDs. For each method the result files give how often it
answered, the five horizons above, changes on reached six-token sites against
Prior, gains, losses, pages up and down, and the through-first-fresh count.
Additional `paired` lines change which methods are compared, in the order listed
in `Panel.add`.

```sh
set -e
base=ai/training/recurrence/after
d=tmp/symbols/recurrence/after
python3 -m unittest ai.training.recurrence.after.test_after
sha256sum -c "$base/before.sha256"
for split in dev test
do
    python3 -m ai.training.recurrence.after.prepare "$split"
    python3 -m ai.training.recurrence.after.write "$split"
    python3 -m ai.training.recurrence.after.write "$split" --control
    python3 -m ai.training.recurrence.after.assess "$split" > "$d/$split.txt"
    cmp "$d/$split.txt" "$base/results/$split.txt"
done
sha256sum -c "$base/development.sha256"
sha256sum -c "$base/issued.sha256"
```

[Development totals](results/dev.txt) and [test totals](results/test.txt)
include uncombined writers and subgroups.
