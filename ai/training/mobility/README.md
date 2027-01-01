# Completing one blank from observed Mobility

[Transferring Mobility to new positions and combining three changes](transfer/README.md)
· [Open candidate sets and grammaticality](open_set/README.md)

[Similarity from Symbols, Part III](../../symbols.md) asks which words satisfy
several positional requirements. On Brown, the two neighboring words admitted
the original word in **2,223 of 4,908** test sentences. Demanding compatibility
with every visible position reduced this to **171**. A single surviving word
could still be wrong.

Try two fragments from the Brown development split after
[preparing the corpus](../README.md).

```sh
python3 -m ai.training.mobility.run --prompt 'club will ___ formally recognized'
python3 -m ai.training.mobility.run --prompt 'sliced out ___ bounds .'
```

- In the first, `will ___ formally` admits `be`, `both`, `it`, `that` and `was`.
  Adding `club` and `recognized` leaves the original `be`.
- In the second, `out ___ bounds` admits `all`, `of` and `the`. Adding `sliced`
  and the period leaves only `the`. The original was `of`.

The fragments are from zero-based rows 40 and 72 of `brown/dev.tsv`. The prompt
accepts space-separated symbols, including punctuation. It prints the set size
and lists the words for sets of at most twelve.

## Rules

Let the missing position be `i`. For every chosen origin `B` at position `j`,
take the **set of alphabetic words A for which i − j belongs to M(A,B)**. For
instance the left neighbor contributes a column of words seen at +1 relative to
it. Each origin occurrence gets its own column. Punctuation occupies positions
and can serve as an origin. Case is folded. Every alphabetic training Mass is
eligible.

1. **Strict** intersects the columns. Each relationship can be witnessed in a
   different training sentence. The intersection does not establish that all of
   them have ever held together.
2. **Relaxed**, an experiment beyond the strict rule, keeps every word
   satisfying the largest positive number of columns. If a strict answer exists
   the two sets coincide. Neither rule breaks ties by frequency.

Count a hit if the original is in the set. **Credit** for a hit is one divided
by the number of tied words, the expected exact recovery under a uniform choice.
Abstentions, other completions and unseen originals receive zero. The displayed
percentages use every blank in the indicated group. The median size excludes
empty sets. A different word can make a good sentence, and an absent observation
does not rule out a position.

## Which origins help?

Brown's training split has 36,119 distinct alphabetic Masses. Of 4,908 test
blanks, 176 have unseen answers. A radius uses every available origin within
that many positions on either side. The Start and End Entities are additional
positions just outside each sentence, used only where indicated. All counts
through the hit column use strict intersection.

| Origins                 | Nonempty | Median | One word | One and correct |  Hits | Strict credit | Relaxed credit |
| ----------------------- | -------: | -----: | -------: | --------------: | ----: | ------------: | -------------: |
| Left neighbor           |    4,720 |    453 |       95 |              14 | 3,092 |         1.34% |          1.34% |
| Right neighbor          |    4,733 |    377 |      106 |              14 | 3,112 |         1.52% |          1.52% |
| Start and End           |    4,908 |  3,480 |        0 |               0 | 3,840 |        0.025% |         0.025% |
| Both neighbors          |    4,300 |     25 |      278 |              63 | 2,223 |         4.43% |          4.67% |
| Both plus Start and End |    4,288 |     23 |      279 |              63 | 2,091 |         4.47% |          4.75% |
| Radius 2                |    3,442 |      6 |      575 |             103 | 1,177 |         5.26% |          6.78% |
| Radius 4                |    2,210 |      2 |      742 |              93 |   480 |         3.71% |          7.48% |
| Radius 8                |    1,219 |      2 |      538 |              60 |   240 |         2.10% |          7.58% |
| All visible             |      792 |      2 |      333 |              34 |   171 |         1.28% |          7.15% |

Of the 4,116 empty intersections using every visible position, 2,434 had at
least one empty column. The other 1,682 occurred despite every column having
some candidate. Ignoring empty columns alone cannot fix those.

The relaxed rule using every visible position returned an answer on all 4,908
blanks. Of its 671 hits, **646** came from the 2,144 blanks whose original Mass
occurred at least 1,000 times in training. For the 1,447 blanks whose answer
occurred 1 to 99 times, both neighbors gave 290 strict hits and all positions
gave just six relaxed hits. For perspective, the most frequent training Mass
`the` fills 290 of 4,908 blanks (5.91%) without any positional information.

### Distance and direction

Use exactly two origins, one on each side. On the same 2,741 Brown blanks with
room for all three comparisons, strict credit fell from **4.55%** at distance 1
to **1.80%** at distance 2 and **1.02%** at distance 4. The three nonempty
counts were similar at 2,390, 2,408 and 2,399.

For direction, use both neighbors on all 4,908 blanks. Reversing the signs asks
for a word seen before the left neighbor and after the right one. Ignoring signs
unions both directions separately at each origin. Shuffling permutes all tokens
within each training sentence with seed 42, preserving lengths, vocabulary,
frequencies and which Masses occur together.

| Training and direction      | Nonempty | Median |  Hits | Strict credit |
| --------------------------- | -------: | -----: | ----: | ------------: |
| Original signed             |    4,300 |     25 | 2,223 |         4.43% |
| Original unsigned           |    4,487 |     50 | 2,347 |         2.20% |
| Unsigned plus Start and End |    4,479 |     46 | 2,195 |         2.25% |
| Original reversed           |    3,898 |     19 |   499 |         0.58% |
| Shuffled signed             |    4,390 |     51 | 1,640 |         1.19% |

Ignoring signs admits 124 more originals but doubles the median size. In an
exploratory follow-up, adding Start and End as separate constraints barely
changed unsigned credit.

**When do the boundaries recover direction?** In a single row, as in Part II,
subtract the two distances to Start to recover the signed offset. Pooling before
subtraction loses information. Take the three rows `a b c`, `b c a`, `c a b`,
and separately take their reversals. In each corpus every letter appears once in
each absolute position. Each distinct pair appears twice at distance 1 and once
at distance 2. Thus **all pooled unsigned pair counts agree**, including pairs
with Start and End. Yet `M(b,a)` changes from `{−2, +1}` to `{−1, +2}`. Keep the
direction or keep the row that relates the two boundary distances. The
[checks](test_run.py) verify this example. The
[sense experiment](../senses/test_run.py) gives a separate example of what even
signed counts can lose.

The independent books split showed the same tradeoff. Among 3,983 blanks (94
unseen), strict neighboring columns retained 2,544 originals, median 54, with
3.60% credit. Unsigned gave 1.52%, reversed 0.62% and shuffled 0.83%. Radius 2
retained 1,677 with 5.09% credit. All positions retained 345 with 2.11% strict
and 5.86% relaxed credit.

## What happens as observations accumulate?

For a fixed blank, adding origins can only shrink the strict intersection.
Adding training rows can only enlarge it. Every original already admitted
therefore stays admitted as the corpus grows, but additional words can dilute
its credit. The only gains come from newly admitted originals.

Take every sixteenth training row, every fourth, then all rows, starting at
zero. Evaluate the same test blanks each time with both neighbors.

| Corpus | Training rows used |  Hits | Median | Strict credit |
| ------ | -----------------: | ----: | -----: | ------------: |
| Brown  |               1/16 |   860 |      6 |         5.16% |
| Brown  |                1/4 | 1,504 |     11 |         5.48% |
| Brown  |                All | 2,223 |     25 |         4.43% |
| Books  |               1/16 | 1,312 |      9 |         6.49% |
| Books  |                1/4 | 1,953 |     21 |         5.55% |
| Books  |                All | 2,544 |     54 |         3.60% |

From one quarter to all of Brown, newly admitted originals contributed 2.22
percentage points. Larger ties among existing hits cost 3.27 points. For books
the corresponding gain and loss were 1.29 and 3.24 points.

### Does a much larger corpus solve this?

WikiText-103 supplies a separate scale check with 1,952 fixed test blanks in
paragraphs. Keep the same nested sampling rule as above. These counts include
all training tokens. Each strict credit column uses all available origins out to
the stated radius. The adjacent columns show the hit count and median nonempty
size for radius 1.

| Training tokens | Unseen | Adjacent hits | Adjacent median | Radius 1 | Radius 2 | Radius 4 |
| --------------- | -----: | ------------: | --------------: | -------: | -------: | -------: |
| 97,586          |    274 |           422 |               5 |    6.24% |    4.18% |    0.77% |
| 391,829         |    146 |           697 |              11 |    6.72% |    6.63% |    2.96% |
| 1,567,857       |     84 |           994 |              27 |    5.05% |    6.45% |    4.81% |
| 6,243,273       |     45 |         1,261 |              75 |    3.09% |    4.75% |    4.80% |
| 24,810,911      |     26 |         1,485 |             204 |    1.93% |    3.16% |    3.77% |
| 99,203,929      |     15 |         1,634 |             523 |    1.19% |    1.89% |    2.79% |

At full scale the two immediate origins kept the original in **83.7%** of
blanks. Only 12 of 1,952 intersections were singletons and just three of those
were correct. Radius 4 kept 927 originals with median size 33. In this setting,
more data gave better evidence that a position is possible, but the observed
sets alone left hundreds of alternatives in a typical neighboring pair.
Additional origins helped at the large end of this sweep. There is no evidence
here for a universal best radius.

**Can the growing vocabulary alone explain this?** In an exploratory control,
freeze the candidate vocabulary at the 13,568 alphabetic Masses present in the
first 1/1,024 sample. Let every new training row provide positional observations
for these Masses and keep all visible origins. The median nonempty adjacent set
still grew from **5 to 422**, even though 485,864 later Masses were excluded as
candidates. On the same 1,952 blanks, hits rose from 422 to 1,493 while strict
credit fell from 6.24% to 1.23%. More observations of familiar candidates
suffice to produce large ties.

WikiText rows can cross sentence boundaries within a paragraph. Compare scales
within each corpus. The evaluation covers 52 Brown documents, two books and 59
WikiText articles. Blanks within a document share context. These are descriptive
comparisons on a single split.

### Do the sets keep growing past a billion tokens?

With all 2,379,580,332 [PG-19 training tokens](../corpus/README.md), the two
neighbors admit **534 of 570** originals. A uniform choice from each nonempty
set would recover about one original in expectation across all 570 blanks. Only
three answers are unique, all wrong. The same matrix admits **622 of 735** Brown
originals. All four unique answers there are wrong too.

For this exploratory extension, use nested prefixes of one fixed shuffle of
PG-19 training books. Stop at the first paragraph end at or past each threshold.
Count the last book even when only partly read.

Use the same 6–40 token rule as Brown on PG-19 test paragraphs. Discard all
copies of case-folded rows repeated in the evaluation pool or found as whole
PG-19 training rows. Within each document take a fixed quota by hashing its ID
and row number. This screening uses the full corpus once and keeps both the
questions and the training order fixed.

- 89 PG-19 books had at least ten eligible questions. Take ten per book. The
  [passage overlap audit](../corpus/overlap.md) flagged 32 of these books.
  Retain **570 blanks in 57 books**.
- Also evaluate this PG-trained matrix on 15 of the original Brown masks per
  test document. For the external check, leave out all three documents with any
  detected passage match (`cd16`, `cg17`, `ck11`), leaving **735 blanks in 49
  documents**.

The overlap audit arrived after the first checkpoints. The saved document
results allow the same screen to apply at every cutoff. The tables use only the
two immediate neighbors. Medians exclude empty sets and credit splits ties as
before.

| Training tokens | Books reached | PG hits | PG median | PG credit | Brown hits | Brown median | Brown credit |
| --------------- | ------------: | ------: | --------: | --------: | ---------: | -----------: | -----------: |
| 1,000,111       |            12 |     285 |        33 |    3.674% |        278 |           28 |       3.402% |
| 10,000,071      |           136 |     399 |       159 |    1.802% |        420 |          100 |       1.870% |
| 100,000,002     |         1,218 |     478 |       795 |    0.906% |        528 |          486 |       0.756% |
| 1,000,000,027   |        12,059 |     524 |     3,622 |    0.318% |        600 |        1,965 |       0.486% |
| 2,379,580,332   |        28,600 |     534 |     6,087 |    0.179% |        622 |      3,314.5 |       0.261% |

Beyond the first billion tokens, the two columns admitted ten more PG originals
while the median set grew from 3,622 to 6,087. The number of originals unseen in
training fell from two to one.

From first to last checkpoint, adjacent credit fell in **52 of 57** PG books and
**45 of 49** Brown documents. Look just at blanks that already admitted the
original at the first cutoff. Every one of these sets grew. The median rose from
56 to 13,914 for the same 285 PG blanks and from 39.5 to 8,578.5 for the same
278 Brown blanks. In Brown's `must ___ eliminated` (`ce29`, test row 1201), `be`
was initially the only answer. It remained possible as the set grew to 2, 44,
202 and finally 311 words.

Training ultimately exposed 2,827,204 distinct alphabetic Masses. Freezing
candidates at the initial 25,613 still left a final median of 4,071 on the 570
PG blanks. Using radius 4 with unrestricted candidates at full scale, 440 of
those originals survived, median 837 and 0.460% credit.

Reinstate the documents set aside for passage overlap, still excluding exact
repeated rows. The denominators now rise to **890 PG blanks and 780 Brown
blanks**.

| Training tokens | Books reached | PG hits | PG median | PG credit | Brown hits | Brown median | Brown credit |
| --------------- | ------------: | ------: | --------: | --------: | ---------: | -----------: | -----------: |
| 1,000,111       |            12 |     412 |        35 |    3.700% |        297 |           29 |       3.352% |
| 10,000,071      |           136 |     593 |     177.5 |    1.675% |        447 |          101 |       1.810% |
| 100,000,002     |         1,218 |     729 |       877 |    1.001% |        560 |          492 |       0.736% |
| 1,000,000,027   |        12,059 |     814 |   3,671.5 |    0.449% |        638 |        2,055 |       0.469% |
| 2,379,580,332   |        28,600 |     837 |     6,194 |    0.365% |        661 |        3,398 |       0.252% |

PG paragraphs may include headings or several sentences. Shorter shared passages
can survive the audit. Brown offers an external check with different text and
tokenization.

**How much do the first few books matter?** Divide the shuffled training order
into ten disjoint blocks of 2,860 books. Start fresh in each block and repeat
the first two cutoffs on the same 570 PG and 735 Brown blanks after screening.
The first block reproduces the first two rows of the screened table. Counting
partly read books, the 1M samples reached 8–17 books and the 10M samples reached
97–137.

| Test blanks | 1M hits |    1M credit | 10M hits |   10M credit |
| ----------- | ------: | -----------: | -------: | -----------: |
| PG-19       | 278–297 | 3.256–4.588% |  390–410 | 1.579–2.192% |
| Brown       | 248–284 | 3.098–4.107% |  410–428 | 1.753–2.120% |

In every block both sets of questions saw more hits and less credit. These
ranges describe variation in early training samples. The later checkpoints above
use only the original order.

## A closer look at Mass in the paper's example

This exploratory check uses Brown training text in place of
[the six example sentences](../example/run.py). There is no list of four choices
constraining the answer.

```sh
python3 -m ai.training.mobility.run --prompt 'The horse jumped over the ___ fence .'
python3 -m ai.training.mobility.run --exact-case --prompt 'The horse jumped over the ___ fence .'
```

With folded case the neighbors admit `a`, `drift`, `log`, `north`, `rail`,
`south`, `wire` and `wooden`. Radius 2 leaves `a` and `north`. Radius 4 and all
visible positions leave just **a**.

We can trace the unexpected `the a fence` to the training rows. Here are some
observations supporting that survivor, with file identifiers and zero-based
`brown/train.txt` rows.

| Required origin | Offset | Witness                | Source      |
| --------------- | -----: | ---------------------- | ----------- |
| horse           |     +4 | `Horse Winner '' is a` | cg26, 20565 |
| jumped          |     +3 | `jumped to 25 a day`   | cd07, 7883  |
| over            |     +2 | `over from a`          | cc13, 6389  |
| the             |     +1 | `the A and B axes`     | cj03, 28228 |
| fence           |     −1 | `a fence`              | cb08, 4943  |

The only witness for `a` at +1 after `the` uses a capital letter as a label.
`wooden fence` occurs in ce13 at row 10430, but `wooden` never appears at +2
from `over`. Requiring exact case throughout removes `a` from the eight adjacent
survivors. It leaves the radius 2 intersection empty. Case separates one
misleading Mass here without restoring the missing observations.

As an exploratory sensitivity check after inspecting these results, keep case
for every origin and candidate throughout alignment on both smaller corpora.
Fold and deduplicate the surviving answers only when scoring, to keep the hidden
task the same. With both neighbors, Brown lost 88 hits (2,223 to 2,135) and
median size went from 25 to 21. Strict credit rose from 4.43% to 4.655%. Books
lost 70 hits (2,544 to 2,474) while credit rose from 3.60% to 3.78%. With every
visible position, strict credit fell in both corpora. Keeping case introduces
its own sparsity.

## Reproduce

Run from the repository root after [preparing the corpora](../corpus/README.md).

```sh
python3 -m ai.training.mobility.test_run
python3 -m ai.training.mobility.run --split test --controls
python3 -m ai.training.mobility.run --corpus books --split test --controls
python3 -m ai.training.mobility.scale --split test
python3 -m ai.training.mobility.run --split test --exact-case
python3 -m ai.training.mobility.run --corpus books --split test --exact-case
```

The separate PG-19 stream used about 2.55 GiB peak memory and 31 minutes on one
CPU here. It saves per-document counts under `tmp/symbols/mobility/pg19.jsonl`.
The second command reads that file. The third uses the prepared individual books
to check the early checkpoints.

```sh
python3 -m ai.training.mobility.pg19
python3 -m ai.training.mobility.pg19 --report-only --include-flagged
python3 -m ai.training.mobility.pg19 --blocks
```

Without `--split test`, `run.py` and `scale.py` use development masks. In the
printed tables, `empty_col` counts blanks with any empty column, `exact` counts
nonempty strict sets, `one` counts singletons, `one_hit` counts correct
singletons and `retained` counts strict hits. The `best` columns refer to the
relaxed rule. In `run.py`, suffixes like `/100` give the lower endpoint of a
training-frequency band, with cuts at 0, 1, 10, 100 and 1,000. In `scale.py`,
`radius1/13568-Masses` labels the fixed vocabulary control on WikiText.

`run.py` stores positions of training occurrences. `scale.py` instead streams
the requested Mass and offset columns. Only visible origins determine which
columns to keep. Training rows alone supply their contents. Running `scale.py`
via `python3 -m ai.training.mobility.scale --corpus brown --split test`
reproduces the corresponding local columns of the smaller experiment. The checks
compare both implementations on repeated Masses and test all 4,096 ordered
four-column patterns on a three-word vocabulary against direct counting.
