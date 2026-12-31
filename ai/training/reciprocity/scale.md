# When does more text confirm a tentative link?

We froze the links found by [recursive alignment](README.md) in Brown training
sentences and looked for new, literal evidence of shared Mobility in PG-19. At
100 million tokens, **68.83%** of comparable pass-2 links had acquired a new
shared frame. Matched random draws gave **63.42%**. Counting partial alignments
in Brown without consulting links between the changed origins gave **69.19%**.
At 2.38 billion tokens recursion was slightly ahead, 90.51% against 90.36%. The
partial alignment alone accounts for essentially all of the pass-2 advantage
over matched random draws. Checks on WikiText and Tatoeba gave similar results.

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

## Can we do as well without checking who is linked to whom?

Keep the same groups and draw sizes. Within each group, prefer pairs with the
highest count under one of two Brown-only rules. Share the last places equally
among pairs tied at the cutoff. If three pairs tie for one place, each
contributes one third when confirmed.

- **Literal** counts common signed origins exactly. Add the number of distinct
  immediate left neighbors shared by the words to the corresponding number on
  the right. This can distinguish seven shared left neighbors from four within
  the same band.
- **Fixed origin** counts partial alignments. As in pass 2, keep a shared narrow
  frame, then look for two more narrow frames disjoint from that first one. Hold
  one endpoint fixed. Allow any Mass at the other endpoint of each row,
  regardless of the links learned for those Masses. Count each fixed endpoint
  once per direction across all qualifying rows.

For example, `not allow themselves` and `not permit himself` count as one fixed
left origin, `not`. This count works even if we know nothing about `themselves`
and `himself`. The check isolates which pairs to prefer given the same candidate
groups and quotas as the recursive rule.

These are follow-up comparisons. The fixed-origin count was one of several
variants tried after seeing the PG-19 results. Other variants restricted the
changed endpoints to Masses with partners, counted possible changes, or used
partner counts or literal counts to distinguish choices. The table gives the
expected number of confirmed pairs for the two rules above
(`fixed-books-literal` and `fixed-books-anchor`).

| Overlap required | Pass | Comparable | Rule         |     1M |      10M |     100M |       1B |     Full |
| ---------------- | ---- | ---------: | ------------ | -----: | -------: | -------: | -------: | -------: |
| No               | 2    |      9,362 | Literal      | 847.17 | 3,311.68 | 6,214.96 | 7,954.72 | 8,305.19 |
| No               | 2    |      9,362 | Fixed origin | 883.47 | 3,502.52 | 6,477.89 | 8,100.52 | 8,459.20 |
| No               | 3–6  |      2,561 | Literal      |  95.25 |   455.29 | 1,148.62 | 1,787.36 | 1,949.43 |
| No               | 3–6  |      2,561 | Fixed origin |  99.12 |   511.00 | 1,196.81 | 1,869.52 | 2,022.27 |
| Yes              | 2    |      1,407 | Literal      | 208.30 |   541.91 |   928.05 | 1,167.17 | 1,227.58 |
| Yes              | 2    |      1,407 | Fixed origin | 212.99 |   581.62 |   969.33 | 1,179.67 | 1,247.69 |
| Yes              | 3–5  |        219 | Literal      |  16.17 |    46.42 |   118.79 |   161.04 |   184.38 |
| Yes              | 3–5  |        219 | Fixed origin |  15.00 |    64.17 |   132.67 |   175.33 |   186.50 |

At 100M the literal count recovers **55%** of the unrestricted pass-2 gain over
random, or 277.89 of 506.93 links. Counting fixed origins goes further. It
replaces an expected 2,720.59 of the 9,362 pass-2 choices and confirms 33.89
more pairs than pass 2 at 100M and 14.80 fewer at full size. For passes 3–6, it
confirms more pairs at all five checkpoints. These comparisons are descriptive.
The groups share words, frames and books and the prefixes are nested.

## Two further checks

We kept the Brown rules fixed and repeated the comparison in two other
collections after choosing the fixed-origin count on PG-19. We rebuilt the
groups for each collection. For WikiText-103, we matched article exposure in
place of book exposure. For Tatoeba, we matched occurrence counts without a
document count. Both checks use only the training text of the new collection,
plus article boundaries for WikiText. Tatoeba sentence links, owners and
translations never enter the count.

| Collection | Overlap required | Pass | Comparable | Recursive | Fixed origin |  Literal |   Random |
| ---------- | ---------------- | ---- | ---------: | --------: | -----------: | -------: | -------: |
| WikiText   | No               | 2    |      7,290 |     4,666 |     4,698.96 | 4,497.53 | 4,268.00 |
| WikiText   | No               | 3–6  |      2,158 |       976 |       996.15 |   938.97 |   865.59 |
| WikiText   | Yes              | 2    |      1,086 |       648 |       629.87 |   602.38 |   537.22 |
| WikiText   | Yes              | 3–5  |        192 |       100 |       114.50 |    97.83 |    91.52 |
| Tatoeba    | No               | 2    |      8,515 |     2,620 |     2,621.74 | 2,477.94 | 2,258.20 |
| Tatoeba    | No               | 3–6  |      2,496 |       403 |       402.23 |   365.35 |   323.57 |
| Tatoeba    | Yes              | 2    |      1,261 |       540 |       540.27 |   513.00 |   437.75 |
| Tatoeba    | Yes              | 3–5  |        219 |        78 |        73.58 |    71.33 |    56.12 |

WikiText had 99,203,929 tokens in 28,472 articles. The fixed-origin rule
replaced an expected 2,252.77 of the 7,290 unrestricted pass-2 choices. It still
came within 0.46 percentage points of the recursive rule. Requiring overlap put
pass 2 ahead by 1.67 points. In the 14,632,040 tokens of Tatoeba the two rules
differed by fewer than two confirmations on either pass-2 comparison. These
checks support using shared partial positions as evidence. The particular link
between the other two endpoints has no consistent advantage.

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

| Overlap required | Match   | Comparable |  100M | Fixed origin |  Literal |   Random |  Full | Fixed origin |  Literal |   Random |
| ---------------- | ------- | ---------: | ----: | -----------: | -------: | -------: | ----: | -----------: | -------: | -------: |
| No               | Partial |      5,791 | 3,840 |     3,844.42 | 3,723.56 | 3,618.62 | 5,249 |     5,218.46 | 5,177.33 | 5,107.20 |
| No               | Strict  |        321 |   209 |       211.50 |   206.00 |   195.33 |   295 |       299.00 |   300.00 |   294.17 |
| Yes              | Partial |        921 |   638 |       661.42 |   630.58 |   597.81 |   840 |       842.50 |   837.50 |   815.16 |
| Yes              | Strict  |        199 |   140 |       136.00 |   136.17 |   125.14 |   191 |       191.50 |   186.00 |   184.55 |

These stricter PG-19 comparisons give much smaller samples. Only 321 of the
original 16,858 unrestricted pass-2 links remain comparable under strict
matching. At full size, the two direct counts each find a few more links than
the recursive rule in that group.

## Reproduce

After the [shared corpus preparation](../README.md), the scan uses `index/text`
and `index/words` for each new collection, plus `index/starts` for WikiText and
Tatoeba. If these are missing, build just the integer streams and supporting
files from the repository root.

```bash
python3 - <<'PY'
from ai.training.completion.build_large import prepare
from ai.training.reciprocity.scale import ROOT
for name in ("pg19", "wiki", "tatoeba"):
    source = ROOT / name
    if not (source / "index/text").exists():
        prepare(source / "train.txt", source / "index")
PY
```

Then run with Python 3.12+ and a C++20 compiler available as `g++`.

```bash
python3 -m unittest ai.training.reciprocity.test_run ai.training.reciprocity.test_scale
python3 -m ai.training.reciprocity.scale
python3 -m ai.training.reciprocity.scale wiki
python3 -m ai.training.reciprocity.scale tatoeba
```

The scanner partitions exact frames into temporary files and processes one
partition at a time. Allow 20 GiB of temporary disk space in addition to the
shared corpus and index. The PG-19 scan and comparison took about five minutes
here on one CPU. A separate count from the original text and book IDs at 1M
agreed on all 15,138 tracked words and 5,054 qualifying pair and frame
combinations before matching. The output also includes `fixed`, which omits book
counts and retains the same groups across checkpoints.
