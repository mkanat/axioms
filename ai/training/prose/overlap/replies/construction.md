# What familiar parts make up an exact new continuation?

Take only [complete exact answers](development.md) absent as a whole from
training and all supplied article text. This is a development follow-up after
seeing the ledger totals. A new answer is counted once per opening. Two
neighboring openings can have answers sharing five of six positions. How much of
the result comes from repetition or overlapping intervals?

## Distinct answers and disjoint intervals

The [distinct-answer check](specific.md) counted each ordered combination of six
case-folded IDs. Every exact unsupplied answer was distinct within its ledger.
There was still substantial overlap of the positions recovered. The disjoint
column gives the maximum number of answers occupying nonoverlapping positions.
The alphabetic and clear columns are separate subsets of the full count. Clear
excludes [whole paragraphs and long runs](../README.md) seen in training.

| Ledger         | Exact | Distinct text | Articles | Disjoint | Alphabetic | Clear paragraph |
| -------------- | ----: | ------------: | -------: | -------: | ---------: | --------------: |
| returns        | 8,842 |         8,842 |    2,460 |    3,038 |      2,866 |           6,296 |
| columns        | 8,795 |         8,795 |    2,419 |    2,986 |      2,873 |           6,247 |
| opening        | 3,042 |         3,042 |    1,011 |    1,113 |        871 |           2,544 |
| opening_column | 3,009 |         3,009 |      985 |    1,087 |        856 |           2,518 |
| support_whole  | 6,871 |         6,871 |    2,009 |    2,327 |      2,161 |           4,999 |
| support_column | 6,809 |         6,809 |    1,960 |    2,269 |      2,160 |           4,931 |
| exchange       |     4 |             4 |        4 |        4 |          1 |               4 |
| J-rest         |   388 |           388 |      136 |      151 |        140 |             280 |
| E-rest         |   325 |           325 |      110 |      126 |        120 |             232 |

For `returns` the 8,842 exact recoveries represent at most 3,038 mutually
disjoint windows. They have 2,460 source articles and can involve similar
constructions. Distinct text by itself is no guarantee of independent
observations. The same answer can appear in multiple ledgers, so the table does
not supply a pooled total.

## Select the openings before considering correctness

The preceding disjoint counts select among answers **after** finding exact
matches. We made a [second selection](opportunity.md) among **all** complete
unsupplied proposals before comparing each one with what followed. In each
paragraph take the first such proposal, skip the next five positions and
continue the same way. Separately, take the first such proposal in each article.
The table gives exact matches over selected proposals with six real positions
ahead. Even a proposal near End gets its turn in selection.

| Choice                  |                     All |      Disjoint proposals |      First per article |
| ----------------------- | ----------------------: | ----------------------: | ---------------------: |
| Return whole            | 8,842 / 488,074 (1.81%) | 2,788 / 332,105 (0.84%) | 1,248 / 41,498 (3.01%) |
| Opening whole           |  3,042 / 42,961 (7.08%) |  1,014 / 27,462 (3.69%) |   731 / 15,950 (4.58%) |
| Selective return whole  | 6,871 / 68,656 (10.01%) |  2,174 / 42,777 (5.08%) | 1,375 / 22,197 (6.19%) |
| Selective return column |  6,809 / 87,501 (7.78%) |  2,124 / 54,026 (3.93%) | 1,328 / 24,441 (5.43%) |

The selective whole rule made at least one unsupplied proposal in 23,482
articles. Its first such proposal faced six actual positions in 22,197. Among
these first proposals, it matched 76 of 384 with a Mass absent from training,
and 482 of 8,137 with all positions alphabetic. Those conditions can overlap. An
unknown Mass had already occurred in the opening and could be placed again. Each
writer selected its own cases. These fractions cannot rank writers on a common
set of openings. See the [full results](results/dev-opportunity.txt) for all
ledgers, including opportunities lost to End.

## Two different questions about familiar Collections

In the [paper](../../../../symbols.md), a Collection can itself be a unit. An
answer might consist of two intact shorter Collections even if the two Masses at
their boundary have never occurred side by side. Check both facts.

1. What is the **minimum number of pieces** that concatenate to the answer? Try
   all 32 choices of cut positions and check each proposed piece.
2. What is the **largest width** such that every consecutive piece of that width
   has been observed? This also tests pieces across the proposed cuts. Width
   zero means one or more unknown Masses.

Use the 8,842 exact unsupplied `returns` answers. A part must occur intact, with
no paragraph crossing. Different parts can have different sources. The
[check](assembly.md) counts all ways the combination could be supported. It does
not identify the actual witnesses that led the writer to choose it.

| Allowed sources               | Cannot assemble | Two pieces | Three | Four | Five | Six |
| ----------------------------- | --------------: | ---------: | ----: | ---: | ---: | --: |
| Training                      |             277 |      6,887 | 1,657 |   20 |    1 |   0 |
| Training and visible opening  |               0 |      7,203 | 1,639 |    0 |    0 |   0 |
| Supplied article alone        |           7,472 |        423 |   425 |  326 |  168 |  28 |
| Training and supplied article |               0 |      7,266 | 1,576 |    0 |    0 |   0 |

Adding the visible opening made every answer possible in two or three pieces, as
expected for this return operation. Even removing overlaps, 2,763 of 3,038 could
be assembled in two and 275 needed three. For the `opening` rule, the counts
under training and visible opening were 2,269 in two and 773 in three. Earlier
article text can add other possible partitions even when a writer did not use
it.

| Allowed sources for returns   | Width 0 |     1 |     2 |     3 |   4 |   5 |
| ----------------------------- | ------: | ----: | ----: | ----: | --: | --: |
| Training                      |     277 | 2,064 | 3,236 | 1,976 | 900 | 389 |
| Training and visible opening  |       0 | 2,062 | 3,359 | 2,067 | 945 | 409 |
| Supplied article alone        |   7,472 | 1,125 |   183 |    42 |  15 |   5 |
| Training and supplied article |       0 | 1,950 | 3,406 | 2,102 | 962 | 422 |

For **2,062** of the exact answers, at least one adjacent pair had no witness
even after adding the visible opening to training. Yet all these answers had a
two- or three-piece assembly. Requiring a positive adjacent observation at every
boundary would exclude these successes. With the disjoint restriction, 598 of
3,038 still lacked an adjacent pair. At the other extreme, only 409 out of 8,842
had both five-position pieces observed in training or the visible opening.

## Does the result survive the stricter return rule?

The [selective rule](../../returns/support/plan.md) still composed every correct
unsupplied answer from two or three uninterrupted pieces. With both the training
corpus and the visible opening available, at least one adjacent pair remained
unfamiliar in roughly one in four correct answers.

| Choice          | Correct unsupplied | Two pieces | Three pieces | Unfamiliar adjacent pair | Pair still unfamiliar with earlier paragraphs |
| --------------- | -----------------: | ---------: | -----------: | -----------------------: | --------------------------------------------: |
| Whole           |              6,871 |      5,500 |        1,371 |                    1,729 |                                         1,640 |
| Column          |              6,809 |      5,450 |        1,359 |                    1,720 |                                         1,629 |
| Whole disjoint  |              2,327 |      2,093 |          234 |                      510 |                                           489 |
| Column disjoint |              2,269 |      2,056 |          213 |                      496 |                                           475 |

In 246 whole and 248 column answers there was even a Mass absent from training.
The opening made that Mass available. These counts describe the set of possible
assemblies and allow pieces to come from different locations.

## Checks and detailed counts

The [exact-match script](exact.py) checks every unsupplied exact result by
searching from the beginning of the article to the last fully visible position.
The [assembly script](assembly.py) tests all 21 intervals of each answer against
each source, including singletons. In the output `n0` means no partition
available and `n2` through `n6` indicate the minimum number of pieces. `k0`
through `k5` indicate the largest width. A whole match would violate the
inclusion criterion.

- The primary [distinct counts](results/dev-primary-exact.txt) and
  [partitions](results/dev-primary-assembly.txt) include the two article history
  choices with zero unsupplied exact replies.
- The additional [distinct counts](results/dev-partners-exact.txt) and
  [partitions](results/dev-partners-assembly.txt) include the partner and
  article-history exchanges.
- The selective [distinct counts](results/dev-support-exact.txt) and
  [partitions](results/dev-support-assembly.txt) keep separate candidate lists
  for whole and column replies.
