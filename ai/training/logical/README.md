# Choosing between two plausible placements

At the end of [Similarity from Symbols](../../symbols.md), both `cold` and
`wooden` fit three observed positions. How could we choose between them? On
WikiText, **counting paragraphs that contained the candidate and the
distinguishing clue** settled 127 of 128 paired choices and got 124 right. Even
after deleting every such paragraph, the two words' relationships with other
Masses could often resolve the choice. Both results weakened on a second set of
prompts and on smaller collections.

## What the test gives away

Each of the [128 pairs](probes.txt) supplies two candidates and two clues. In
`the _ barked .` and `the _ chirped .`, place `dog` and `bird` once each. Only
the clue changes. A preference for the commoner answer alone earns half credit.
The algorithm knows which Mass varies, both candidate Masses and the two
positions. This is a constrained choice. It doesn't discover the clue or produce
the candidates.

A row gives the group, candidates `x y`, clues `u v` and template. The author
prefers `x` for `u` and `y` for `v`. The symbols `_` and `*` locate the blank
and clue. Each of four groups has 32 pairs. The first two put an actor beside an
action or a quality beside an object. The last two separate the positions. The
last group also holds an ambiguous Mass fixed, as in
`the bark of the tree was _ .` and `the bark of the dog was _ .` A good choice
here needn't involve identifying the sense of `bark`, since the system can use
`tree` and `dog` alone.

An agent wrote the prompts before measuring corpus evidence. A second agent read
all 256 prompts in shuffled order with shuffled choices, without the key or
corpus. The [audit](audit.txt) records agreement (`+`, 234 prompts), the other
choice (`-`, one prompt) or no clear preference (`?`, 21 prompts). For example,
a drummer could practice a song, and `the _ man` permits both `thin` and
`blind`. All original cases remain. A third agent independently wrote
[64 more pairs](replication.txt), replacing one duplicate before scoring. Some
words recur. The labels express judgments of ordinary usage and enter only the
evaluation.

## Using the distinguishing clue directly

Use just the training rows from each [collection](../corpus/README.md)
separately. A row is a sentence in Brown and Books, a paragraph in WikiText.
Casefold the supplied tokens and measure two kinds of evidence for each
candidate and clue.

- Whether the blank's signed displacement from the clue belongs to the paper's
  observed set of positions, or how many rows witness it.
- Whether the set is nonempty, or how many rows witness any displacement.

Each row counts at most once per link. These are positions relative to one
origin, so matches don't require the full phrase. The pairing rule is an
experiment. Prefer more supported links out of two, then a larger product of the
two counts, then a larger sum. The product compares two assignments using each
Mass once. When all links occur, a multiplicative factor specific to one Mass
cancels in that comparison.

Cells give **wins / losses / ties**. The first three columns use the 128
original pairs. The fourth uses the 64 new ones on WikiText.

| Direct evidence         |    Brown |    Books |     Wiki | Wiki replication |
| ----------------------- | -------: | -------: | -------: | ---------------: |
| Signed position seen    | 26/1/101 | 21/0/107 |  94/5/29 |          41/0/23 |
| Rows at signed position |  27/2/99 | 21/0/107 | 108/5/15 |          43/1/20 |
| Any position seen       |  60/5/63 |  51/4/73 | 21/1/106 |          22/3/39 |
| Rows at any position    |  64/7/57 |  60/5/63 |  124/3/1 |           57/6/1 |

All four links occur somewhere in 104 of 128 Wiki pairs, so existence alone
often ties. With half credit for ties, counting paragraphs gave 97.3% and 89.8%
on the two sets. The 106 original pairs with two audit agreements gave 102/3/1.
Prioritizing exact counts, then any-position counts, then repeated shared
origins below gave 120/7/1 and 61/3/0. The choice of priority can help or hurt.

For `wooden` and `cold`, Wiki supplied 10 paragraphs with `wooden fence` and 145
with `cold weather`, zero with either crossed adjacency. A failure illustrates
the coverage rule. At any position, `silver` with `coin` appeared in 314
paragraphs and `soft` with `pillow` in none. The crossed links appeared in five
and six. Covering both links wins, even here.

## Can another origin stand in for missing observations?

For each pair, delete **every row containing either candidate and either clue**
before making indirect comparisons. Exclude all four tested Masses as
intermediate origins. The rows supporting two sides of a link must now be
different. The following are candidate ways of aligning by Mobility.

- Count shared Masses at offsets `d` in `{-2, -1, 1, 2}` from both candidate and
  clue. To place the candidate at `s` relative to the clue, instead require the
  other Mass at `d` from the candidate and `d + s` from the clue. A control uses
  `d - s`. Each matching Mass and offset counts once.
- Drop the distance and count shared other Masses, optionally requiring each to
  occur in at least two rows with each side.
- In an exploratory follow-up, keep only the 64 closest other Masses with
  repeated evidence for each word. For word `w` and other Mass `r`, compare both
  fractions of rows shared. Rank by the smaller fraction, equivalently
  `rows(w and r) / max(rows(w), rows(r))`, including cutoff ties. The excluded
  rows are removed from both denominators. Count the overlap of these two sets.
  Compare with retaining the 64 largest raw shared-row counts instead. We chose
  64 before testing the second author's pairs.

| Indirect evidence             |    Brown |    Books |      Wiki | Wiki replication |
| ----------------------------- | -------: | -------: | --------: | ---------------: |
| Same offsets                  |  74/48/6 |  75/45/8 |  102/26/0 |          42/21/1 |
| Requested displacement        |  61/61/6 |  63/56/9 |  103/25/0 |          44/20/0 |
| Reversed displacement         |  71/51/6 | 69/48/11 |  101/27/0 |          44/20/0 |
| All shared origins            |  82/46/0 |  78/49/1 |   96/32/0 |          43/21/0 |
| Repeated shared origins       |  75/47/6 |  72/47/9 |   92/34/2 |          39/24/1 |
| Top 64 by raw counts          |  87/32/9 | 68/49/11 |   97/28/3 |          41/19/4 |
| Top 64 by reciprocal coverage | 66/49/13 | 70/45/13 | 104/11/13 |          42/5/17 |

The reversal control gave the same number right on the replication. These
results give little reason to credit exact displacement for indirect successes.
A shared subject or activity can explain an association. The reciprocal rule
scored 86.3% and 78.9% on Wiki. Changing the cutoff to 16 gave 72.7% and 59.4%,
and 256 gave 83.2% and 78.9%.

A stricter check (`matched`) requires both candidates to have occupied the
required signed positions relative to the nearest unchanged Mass on each side,
after the deletions. These can be separate observations, as in the paper's
matrix. The reciprocal rule still gave 97/11/13 on the 121 qualifying Wiki pairs
and 37/3/12 on 52 from the second author. Brown gave 40/25/6 on 71 and Books
gave 33/16/3 on 52.

For example, remove all Wiki paragraphs that contain `wooden` or `cold` together
with `fence` or `weather`. The 64-origin rule finds `erected`, `gate` and
`surrounded` for both `wooden` and `fence`, and 33 shared Masses for `cold` and
`weather`, including `rain`, `temperature` and `winter`. Neither crossed link
has any. A counterexample is `the _ rang .` The rule prefers `candle` to `phone`
because `candle` and `rang` share `candlelight` and `vigil`.

With `--documents` the indirect tests omit entire documents containing either
candidate anywhere and either clue anywhere, even in separate rows. The
reciprocal rule then gets 80/18/30 on Wiki (74.2%), 66/50/12 on Brown (56.2%)
and 3/3/122 on Books (50.0%). Only seven books supply training rows. Removing
whole sources can eliminate almost all evidence. Only `erected` now links
`wooden` and `fence`. The two crossed links still have no support.

**Artificially missing links and naturally missing links differ.** Only one
original Wiki pair had no observed link anywhere. On the 54 Brown and 57 Books
pairs with none, the reciprocal rule got 22/23/9 and 28/23/6. The smaller
corpora provide little advantage on these cases. The sources also differ in
genre and row length, so the comparison can't isolate scale.

## What changes with more articles?

Repeat the 128 original pairs on the
[nested Wiki samples](../scale_meaning/README.md#how-much-text-does-it-take).
Keep each article intact. Give ties half credit.

|     Tokens | Any position seen | Rows at any position | Rows at signed position | Reciprocal 64 after deletions |
| ---------: | ----------------: | -------------------: | ----------------------: | ----------------------------: |
|  1,147,150 |             73.8% |                82.8% |                   59.8% |                         69.9% |
|  9,962,723 |             69.1% |                93.0% |                   78.9% |                         77.0% |
| 99,203,929 |             57.8% |                97.3% |                   90.2% |                         86.3% |

More text turned an increasing number of yes/no decisions into ties (57, 75 and
106). Counting supporting paragraphs preserved distinctions. Even within Wiki,
real absences proved difficult. On the 24 pairs with no observed candidate–clue
links in the smallest sample, the reciprocal rule had four successes, four
errors and 16 ties.

## Looking at the shared origin in turn

An exploratory second pass asks whether the _same use_ of a shared Mass might
explain the link. For `the * station had no _ .`, the clues are `radio` and
`train`, and the choices are `music` and `passengers`. After deleting the direct
Wiki paragraphs the reciprocal rule gives 19 shared origins for each preferred
link. The only shared origins for `music` and `train` are `track` and `tracks`.
For `passengers` and `radio` they are `station` and `stations`. With
whole-article deletions, the preferred counts fall to zero and 12, against two
and one. The coverage rule switches to the wrong pairing.

For each shared origin such as `track`, align all its occurrences on the
candidate side and the clue side separately. Keep the same deletions. Check
whether at least one immediate neighbor matches on the same side, compare a
match on opposite sides, then require a matching pair of neighbors in the same
occurrence. Each retained origin contributes once. The four Masses being tested
cannot serve as neighbors.

| Neighbor requirement    |    Brown |    Books |      Wiki | Wiki second set |
| ----------------------- | -------: | -------: | --------: | --------------: |
| Same side               | 64/49/15 | 67/43/18 | 104/10/14 |         41/5/18 |
| Opposite sides          | 40/36/52 | 45/31/52 |  103/9/16 |         40/5/19 |
| Both neighbors together | 38/20/70 | 44/18/66 | 103/10/15 |         38/6/20 |

**Requiring both neighbors failed to resolve the ambiguity.** On Wiki the check
retained 1,314 of 1,359 shared origins on preferred links and 296 of 306 on
crossed links, counting each origin separately per link. All four crossed
origins in the station example survived. Both kinds of `track` can have `the` on
the left and `was` on the right. A second alignment can reproduce the shared
Mobility that made the Meanings difficult to distinguish.

## One completion at a time

For each clue separately, compare the fraction of each candidate's rows that
contain the clue, or the fraction of its other origins shared with the clue. An
empty candidate set gives zero. The indirect deletions still use both clues, but
either word may now win twice.

| Evidence                      | Brown, 256 | Books, 256 | Wiki, 256 | Wiki replication, 128 |
| ----------------------------- | ---------: | ---------: | --------: | --------------------: |
| Rows at any position          |  90/13/153 |  82/19/155 |  235/14/7 |             104/10/14 |
| All shared origins            | 129/117/10 | 124/100/32 | 137/117/2 |               67/60/1 |
| Top 64 by raw counts          | 127/113/16 | 109/100/47 | 141/87/28 |              60/57/11 |
| Top 64 by reciprocal coverage |  120/91/45 |  110/71/75 | 159/34/63 |              57/10/61 |

The two-answer constraint did much of the work for unrestricted overlap.
Reciprocal coverage retained part of its advantage on the two Wiki sets (74.4%
and 68.4%), with many ties on the second.

## Where direction matters

As a separate check, try placing `doctors` and `patients` in `_ treat _`. Each
of [40 triples](direction.txt) gives a preferred order. Both assignments have
identical unsigned distances and identical paragraph membership. Direction-free
evidence therefore ties on all 40. Compare signed adjacency with allowing one to
four places on the indicated side of the middle Mass.

A third test excludes every row containing the middle word or both outside
words. Count how many other Masses have had `doctors` immediately to their left
in one row and `patients` immediately to their right in another, then compare
with the reverse. This tests a general preference for one order. It makes the
same comparison for any action after the exclusions.

| Placement                         |    Brown |  Books |    Wiki | Last 20 Wiki |
| --------------------------------- | -------: | -----: | ------: | -----------: |
| Signed adjacency                  |   4/0/36 | 3/0/37 |  34/2/4 |       15/1/4 |
| Within four on the indicated side |   7/2/31 | 6/1/33 |  38/2/0 |       18/2/0 |
| Other middle Masses               | 13/16/11 | 4/7/29 | 28/11/1 |       12/7/1 |

The first 20 triples can give away the answer through grammar or animacy, as in
`people eat food`. The last 20 use two animate plurals. These additional
agent-authored preferences have no independent audit. Even `doctors help nurses`
and `nurses help doctors` can both sound natural.

## Reproduction

Run from the repository root after preparing the [corpora](../corpus/README.md).

```sh
python3 -m unittest ai.training.logical.test_logical
for corpus in brown books wiki
do
    python3 -m ai.training.logical.run "$corpus" --realign
    python3 -m ai.training.logical.run "$corpus" --replication --realign
    python3 -m ai.training.logical.run "$corpus" --documents
    python3 -m ai.training.logical.direction "$corpus"
done
python3 -m ai.training.logical.run wiki --percent 1
python3 -m ai.training.logical.run wiki --percent 10
```

Pass `--pairs` to `run` to see counts and the shared origins retained at 64 by
reciprocal coverage. Each list follows the order `(x,u)`, `(y,v)`, `(x,v)`,
`(y,u)`. The tables keep ties and unseen words. The `seen` column separately
requires all four Masses in training, which holds in 118 Brown, 90 Books and 127
Wiki pairs on the original prompts.
