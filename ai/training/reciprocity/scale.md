# When does more text confirm a tentative link?

We froze the links found by [recursive alignment](README.md) in Brown training
sentences and looked for new, literal evidence of shared Mobility in PG-19. At
100 million tokens, **68.83%** of comparable pass-2 links had acquired a new
shared frame. Choosing pairs by the number of positions they shared in Brown
gave **66.38%**. Random draws from the same groups gave **63.42%**. At 2.38
billion tokens these rates reached **90.51%**, **88.71%** and **87.01%**. For
later passes, the direct count came close to matching recursive alignment.

This experiment varies the amount of evidence available to check a link.
Training stays fixed. A shared position confirms one prediction about Mobility
and leaves the relation between the two Meanings open.

## A test on new positions

Pass 2 linked two Masses `x` and `y` in Brown when they shared one narrow frame
and a link between origins let us align two more rows. Can we now find a second
literal frame `L _ R` filled by both words?

- Look in successively longer prefixes of PG-19's training books. The shared
  preparation orders books by a hash of their IDs. Stop at the first paragraph
  boundary at or after each token limit. Case-fold, keep punctuation and stay
  within paragraph boundaries.
- Require both `L x R` and `L y R` to be new relative to Brown training. The two
  endpoints must be distinct and disjoint from the endpoints of at least one
  narrow frame the pair shared in Brown.
- Check width separately in each corpus. A frame in PG-19 ceases to qualify when
  it reaches six distinct occupants, including punctuation. A pair can therefore
  lose evidence as a prefix grows. Count each pair once if it has any qualifying
  frame at the checkpoint.
- Also count pairs whose two fillings can be witnessed in different PG-19 books.
  Separate book IDs can still share passages.

This check uses only Brown to form hypotheses. We excluded the smaller Books
corpus from this experiment because it overlaps PG-19.

### A frame can qualify and then drop out

In Brown the pair `allow` and `permit` shared `to _ use`. Pass 2 linked them by
aligning `themselves` with `himself`. No new frame confirmed this pair through
100M. At 1B, `not _ civilians` had exactly five occupants, including `permit` in
book `pg35358` and `allow` in `pg34843`. A quotation mark became the sixth
occupant in `pg29491`, so this frame dropped out. By the last checkpoint four
other frames qualified, including `cannot _ pupils` with `permit` in `pg53407`
and `allow` in `pg34347`.

## Matched alternatives

Start with all Brown pairs sharing at least one narrow frame and lacking a
pass-1 link. For the check on passes 3 and later, also remove pass-2 links. In
each comparison require both words to occur in PG-19. Use three kinds of
evidence to match pairs.

- Count the narrow frames shared in Brown. Match this number exactly.
- Count common left and common right origins in Brown separately.
- For each word count its occurrences in Brown and in PG-19 and its number of
  distinct PG-19 books. Keep these three counts together for each word.

Use count bands 1, 2–3, 4–7, etc. except for the exact match. In each group draw
as many pairs as the rule chose, without replacement, including the rule's
choices among the possibilities. The expected count equals the sum of each
group's draw size times its fraction with evidence. Omit groups where the rule
chose all or none. Those groups allow no choice.

The main comparison (`fixed-books`) uses counts from all PG-19 training books to
keep the same pairs at every checkpoint. These counts affect only the
comparison. Of 16,858 pass-2 links, 16,836 have both words in PG-19 and
**9,362** permit a comparison. Counts below give observed links and the exact
expectation for matched random draws rounded to two decimals. The excess over
random is in percentage points.

|        Tokens | Books reached | Shared | Expected | Excess | Different books | Expected |
| ------------: | ------------: | -----: | -------: | -----: | --------------: | -------: |
|     1,000,111 |            12 |    893 |   765.73 |   1.36 |             592 |   504.39 |
|    10,000,071 |           136 |  3,466 | 3,068.76 |   4.24 |           3,280 | 2,910.57 |
|   100,000,002 |         1,218 |  6,444 | 5,937.07 |   5.41 |           6,320 | 5,813.86 |
| 1,000,000,027 |        12,059 |  8,071 | 7,702.24 |   3.94 |           8,006 | 7,641.13 |
| 2,379,580,332 |        28,600 |  8,474 | 8,146.19 |   3.50 |           8,428 | 8,099.09 |

Using only occurrence counts available at each checkpoint (`current`), with no
book count, also gives an excess. At 1M it is 892 links against 763.06 expected
out of 9,528 comparable links. At 100M it is 6,795 against 6,202.90 out of
10,138. At full size it is 9,275 against 8,884.86 out of 10,350.

## Do later passes still help?

Here each cell gives observed / random links with a new frame. The same fixed
comparison also covers links from later passes and a separate run requiring at
least one eighth of each word's signed columns to coincide. This requirement
applies when forming links and when selecting alternatives.

| Overlap required | Pass | Proposed | Both words in PG-19 | Comparable |           1M |          10M |             100M |               1B |             Full |
| ---------------- | ---- | -------: | ------------------: | ---------: | -----------: | -----------: | ---------------: | ---------------: | ---------------: |
| No               | 3–6  |    3,709 |               3,702 |      2,561 |   92 / 82.94 | 469 / 403.67 | 1,139 / 1,038.27 | 1,788 / 1,683.50 | 1,960 / 1,883.10 |
| Yes              | 2    |    2,184 |               2,182 |      1,407 | 225 / 174.75 | 574 / 470.81 |     958 / 832.87 | 1,181 / 1,092.68 | 1,255 / 1,170.27 |
| Yes              | 3–5  |      290 |                 290 |        219 |   15 / 11.27 |   62 / 46.54 |     124 / 107.05 |     170 / 157.79 |     186 / 174.01 |

### Can a direct count predict new positions as well?

The bands above let a pair sharing seven left origins compete with a pair
sharing four. In a follow-up check, keep every group and its draw size fixed.
Choose the pairs with the largest **exact count of common signed origins** in
Brown. Add the number of distinct immediate left neighbors shared by the words
to the corresponding number on the right. Share the last places equally among
pairs tied at the cutoff. If three pairs tie for one place, each contributes one
third when confirmed. This choice within a group uses Brown alone.

The table gives the expected number of confirmed pairs for this rule
(`fixed-books-literal`) on the same comparable sets.

| Overlap required | Pass | Comparable |     1M |      10M |     100M |       1B |     Full |
| ---------------- | ---- | ---------: | -----: | -------: | -------: | -------: | -------: |
| No               | 2    |      9,362 | 847.17 | 3,311.68 | 6,214.96 | 7,954.72 | 8,305.19 |
| No               | 3–6  |      2,561 |  95.25 |   455.29 | 1,148.62 | 1,787.36 | 1,949.43 |
| Yes              | 2    |      1,407 | 208.30 |   541.91 |   928.05 | 1,167.17 | 1,227.58 |
| Yes              | 3–5  |        219 |  16.17 |    46.42 |   118.79 |   161.04 |   184.38 |

At 100M the direct count recovers **55%** of the unrestricted pass-2 gain over
random, or 277.89 of 506.93 links. Pass 2 retains an advantage of 2.45
percentage points. For passes 3–6, the direct count gives 1,148.62 confirmations
against 1,139 from recursion. At full size the order reverses by a similarly
small amount, 1,949.43 against 1,960. These later passes offer little evidence
of added value over literal positions. Requiring overlap leaves smaller groups.
The groups share words, frames and books, and the prefixes are nested. These
comparisons are descriptive.

## How much does the identity of the aligned origin matter?

After seeing the results we made the pass-2 alternatives harder. Require a
second alignment in Brown with one endpoint unchanged and the same disjointness
and width rules. Both changed endpoints must have pass-1 partners. Alternatives
can use endpoints whose partners are other words.

- **Partial** adds a match on the number of distinct signed origins that can
  stay fixed in such an alignment.
- **Strict** also matches the number of possible swaps of the other endpoint and
  the sum over these swaps of the product of their two pass-1 partner counts.
  This checks for an advantage from having many chances to find a link. Count
  each swap once per fixed signed origin. Use count bands throughout.

| Overlap required | Match   | Comparable |  100M |  Literal |   Random |  Full |  Literal |   Random |
| ---------------- | ------- | ---------: | ----: | -------: | -------: | ----: | -------: | -------: |
| No               | Partial |      5,791 | 3,840 | 3,723.56 | 3,618.62 | 5,249 | 5,177.33 | 5,107.20 |
| No               | Strict  |        321 |   209 |   206.00 |   195.33 |   295 |   300.00 |   294.17 |
| Yes              | Partial |        921 |   638 |   630.58 |   597.81 |   840 |   837.50 |   815.16 |
| Yes              | Strict  |        199 |   140 |   136.17 |   125.14 |   191 |   186.00 |   184.55 |

In the strict unrestricted comparison at 100M, pass 2 finds three more links
than the literal rule. At full size it finds five fewer. Only 321 of the
original 16,858 remain comparable there. These checks leave uncertainty about
how much of the advantage depends on the specific pass-1 partner.

## Reproduce

After the [shared Brown and PG-19 preparation](../README.md), use the full PG-19
`index/text` and `index/words`. If these are missing, build just the integer
stream and its supporting files from the repository root.

```bash
python3 - <<'PY'
from ai.training.completion.build_large import prepare
from ai.training.reciprocity.scale import PG
prepare(PG / "train.txt", PG / "index")
PY
```

Then run with Python 3.12+ and a C++20 compiler available as `g++`.

```bash
python3 -m unittest ai.training.reciprocity.test_run ai.training.reciprocity.test_scale
python3 -m ai.training.reciprocity.scale
```

The scanner partitions exact frames into temporary files and processes one
partition at a time. Allow 20 GiB of temporary disk space in addition to the
shared corpus and index. The scan and comparison took about five minutes here on
one CPU. A separate count from the original text and book IDs at 1M agreed on
all 15,138 tracked words and 5,054 qualifying pair and frame combinations before
matching. The output also includes `fixed`, which omits book counts and retains
the same groups across checkpoints.
