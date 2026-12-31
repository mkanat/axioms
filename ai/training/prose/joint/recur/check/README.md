# Does replay reproduce the choices?

Yes on the [small rehearsal](../../../files.md), including steps where the
writer changed its mind or ran out of support. The
[opening and replay checks](plan.md) concern what the system wrote from a
prompt. The [score check](score.py) examines the author's actual words only
after the choices are fixed. All numbers here use the 6,000 training and 500
development articles of the rehearsal.

## Isolation and counts

The [reader](reader.py) checked **75,452** cuts against training postings, using
the independent [placement search](../../gap/check/sample.py) and
[negative-address vote](../../exchange/check/votes.py). It kept 1,180 sampled
openings, 29 first whole transfers and 9 first column transfers. The groups
overlap at one opening. Their union has **1,217** openings.

At each step the [replay](replay.py) supplied the initial visible words and that
rule's own previous decisions. It repeated searches even when two paths agreed.
It reproduced the 80 fields at every start and all nine fields of the
[diagnostic trace](../record.hpp). There were **38,031** active decisions, with
204 immediate End choices and 480 immediate silences. Two paths fell silent
after supplying at least one Mass.

A [probe](probe.cpp) ran in a scratch copy holding only training files and
isolated requests. It agreed on all 9,496 distinct prefix readings counted
within openings. These included 300 marked ballots, counting both columns and
wholes before requiring article variation. Each comparison included both
original votes, both marked records, and the 36 direct output positions. A
second pass reversed the order of the prompts, changed their identifying numbers
and group bits, put decoys beyond the visible span and permuted unfamiliar
spellings. All the choices and evidence survived translation back.

The [scorer](score.py) reproduced all numerical fields across 78 summary rows,
600 paired comparisons, 84 movement rows and 48 shifted-position comparisons. It
searched training directly for each full proposal, the author's sixes and the
whole-paragraph or 32-position overlap exclusions. The broad sample illustrates
why the denominators matter. The direct One column got 294 of 1,180 first
positions including End. It got 42 of 1,056 exact sixes with six real positions
left, and 69 of 1,180 replies through six or earlier End. Silence is always a
miss.

## How much can one more position change?

Literal Column was identical in all 1,217 direct and repeated continuations. The
[proof](plan.md) follows from maximal width and source order. Literal Whole
changed 56 times. Consider the [tiny case](test_reader.py) below with one
visible Mass, named 1.

| Count | Six following Masses | Seventh Mass |
| ----: | -------------------- | ------------ |
|     1 | 2 3 4 5 6 7          | 10           |
|     1 | 2 3 4 5 6 7          | 11           |
|     1 | 2 3 4 5 6 7          | 12           |
|     2 | 2 8 9 10 11 12       | 13           |

Initially the first three rows agree. After 2, their next six all differ. The
last two agree on 8 9 10 11 12 13. Repeating the whole choice gives 8 where the
initial one gave 3. The same sites were still available.

## A fixed return and a moving right boundary

The [interval replay](interval.py) verified 28 first returns after at least one
unmarked word, all four comparisons per return and all 19 reported fields. It
searched anew at length L+j by using an intact interval for each possible
disagreement. It checked that excluding a newly admitted disagreement at the old
final position left **exactly** the surviving earlier sites. The
[four fixed-prefix elections](../interval.md) agreed on the counts shown below
whether or not that position was admitted.

| Initial evidence                                            | Openings | Author used X | Free whole returned X | Fixed prefix, six new positions | Fixed prefix, remaining positions |
| ----------------------------------------------------------- | -------: | ------------: | --------------------: | ------------------------------: | --------------------------------: |
| Different articles and Ys on the same complete marked reply |       17 |            11 |                    14 |                              16 |                                17 |
| Different articles and Ys on the same marked positions only |       11 |             1 |                     4 |                               4 |                                 4 |
| All                                                         |       28 |            12 |                    18 |                              20 |                                21 |

The last three columns count confirmations at the intended X position. The free
writer got the actual Mass there nine times. Both fixed-prefix versions got it
11 times. Shortening the horizon restored one more confirmation without
increasing agreement with the author. A preserved placement can still supply a
poor choice. The rehearsal has few examples in these groups.

**Why the leader can persist.** With only old sites and the remaining horizon,
all voters for the original winning marked reply survive. Its first j positions
were unmarked, so they all supplied precisely the appended words. Each surviving
site's later marks shift by j, referring to the same earlier position. If
distinct earlier marked replies remain distinct, no competitor can gain votes
and source-order ties are preserved. The original leader retains its lead. If it
had varied support on the complete marked reply, that support survives too. We
found no merger and no change of the leading marked reply in the 28 cases. Seven
lost the required variation across articles.

The condition on distinct replies matters. In
[the merger check](test_reader.py), one competing row marks a Mass among the
appended words. Two others have those same words unmarked. Stripping that prefix
unites the three votes and defeats a previously leading group of two. The tests
also cover the search-width ceiling, a newly admitted earlier disagreement,
transfer of an unknown spelling, tied End, two marks in one reply, and every
opening of lengths one to four over four Masses in a small collection of
paragraphs.

## Reproduction

After preparing the [pilot](../../../files.md), the
[literal catalog](../../../literal/live.md) and the [re-alignment](../plan.md)
and [fixed-prefix](../interval.md) outputs, run these checks from the repository
root.

```sh
python3 -m unittest ai.training.prose.joint.recur.check.test_reader
python3 -m ai.training.prose.joint.recur.check.replay
python3 -m ai.training.prose.joint.recur.check.score
python3 -m ai.training.prose.joint.recur.check.sample pilot
```

The last command rehearses the [systematic sample](sample.md) on 128 starts and
checks every membership flag. This smaller reader may reuse very large literal
ballots. The full pilot replay counted all of them independently.
