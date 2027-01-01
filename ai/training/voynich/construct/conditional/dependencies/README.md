# Does the word in the middle change how the other two go together?

**Yes in some English examples. The manuscript leaves this open.** We found an
English contrast that recurred on every held group despite identical evidence
from pairs. Another frequent contrast reversed strongly enough to bring the
aggregate below half. Neither reading of Voynich supplied a complete held
comparison at that level. A less demanding check found a small preference for
the observed groupings, also available from spelling.

[Plan and follow-up](plan.md) · [Quartets](cross.py) ·
[Training selections](examples.tsv) · [Held results](scores.tsv) ·
[Two-triple check](swap.py) · [Its results](swaps.tsv)

## A relationship that disappears in the pair matrix

These are counts in the first training split of full Brown. Each row compares
two placements of the right word, keeping the other two positions fixed.

| First two |   a | in |
| --------- | --: | -: |
| he is     |  42 |  4 |
| it is     |  92 | 21 |
| he was    |  62 | 31 |
| it was    | 128 | 16 |

With `is`, the ratio of `a` to `in` is higher after `he` than after `it` (42/4
versus 92/21). With `was`, it is lower (62/31 versus 128/16). Compare the two
possible collections of witnesses.

| First     | Crossed   |
| --------- | --------- |
| he is a   | he is in  |
| it is in  | it is a   |
| he was in | he was a  |
| it was a  | it was in |

Look at either column in isolation. Each contains `he is` once, `he was` once,
`he … in` once, and so on. **All three projections onto pairs agree exactly**,
including counts, direction and distance. The
[Mobility matrix](../../../../../symbols.md#4-combining-the-matrices) could
describe either collection. Even adding a separate score for every pair, with
arbitrary weights for frequency or spelling, always ties. The columns differ in
which relationships occurred together. Each of the eight possible triples
belongs to exactly one column.

Multiply the four training counts on each side. This counts ways to choose a
witness for every row. Here 42 × 21 × 31 × 128 exceeds 4 × 92 × 62 × 16. The
first collection won in training and on held documents in all five folds, with
**5,424 versus 857** held sets overall. This contrast was among the top five by
training margin each time. We chose it for illustration after scoring. These are
positions in filtered text. Even the two pronouns can serve different
grammatical functions. The counts cannot distinguish grammar, genre and subject
matter from a difference of Meaning.

## What usually happened?

Count every consecutive triple in a supplied sentence or manuscript line. Keep
the 12 most common training values on each flank and 16 in the middle,
separately. Take every choice of two per column, giving up to 522,720 sets of
eight cells per fit. We call each such comparison a cube. Held documents,
including folio groups, are dealt into four groups by hash order within each
fold. A grouping audit after scoring moved f86 to the group of f85 and fRos so
each foldout supplies at most one witness. The outer train and test splits were
already intact. A held quartet chooses one occurrence per row of one column
above, each from a different group, in any order. Both columns can earn
witnesses. Count each quartet separately and give ties half credit. Never use
tags or a dictionary.

Of 869,109 held triple occurrences across full Brown, the test yielded **1,047
cubes** summed over folds. Training made a choice on 775. The result was 37,090
wins, 48,408 losses and 2,612 ties, or **43.58%** (35.91–65.44% across folds).
Requiring every training cell positive gave 42.89%. These quartets reuse
occurrences heavily. Replacing `in` with `the` in the example above accounts for
45,870 of 88,110 quartets. In the last fold alone the learner favored the
crossed column and lost 17,619 to 3,636. Omitting this one cube across folds
after inspection gives 64.41%. That sensitivity limits what we can conclude from
either score.

In 25 fits on the five smaller English samples only one held quartet qualified
and the learner tied. No quartet qualified among 26,835 held manuscript triples
or 24,374 with uncertain spaces joined. For example, training in `s0` favors
`chedy … chedy` and `shedy … shedy` around `chol`, with the opposite pairing
around `qokaiin`. The four counts are 2, 2, 1 and 1. There was no held test of
the complete contrast. Sparse evidence can produce an apparently decisive choice
when just one zero would eliminate an entire product.

## Can we check part of the relationship with fewer witnesses?

In an exploratory [second test](swaps.tsv), keep **two** triples with the same
middle word, different words on each flank and different held groups. Swap their
right words. All four adjacent pairs must occur in training triples and are
unchanged as a set. For the two distance-two pairs require exactly the same two
training counts in either order before and after swapping. The pair identities
at this distance do change. Prefer the higher **sum** of training triple counts
so one witness can suffice. Use all words. Only in full Brown cap each center at
500 distinct eligible held flank pairs by hash order before pairing.

For instance, `s0` contains `r ol dain` and `qokain ol ol`. Training saw
`r … dain` once and `qokain … ol` four times. Crossing gives four and one. Only
`r ol dain` had occurred as a triple, once. That one witness chose the observed
assignment. In joined `j0`, `qokar ol chedy` and `qokain ol ol` lost to the
crossed assignment because `qokain ol chedy` occurred twice. We picked these
examples after scoring.

| Text          |    Wins | Losses |      Ties | Credit |        Range | Pool by spelling | All pairs witnessed, credit (decisions) |
| ------------- | ------: | -----: | --------: | -----: | -----------: | ---------------: | --------------------------------------: |
| Small English |   5,050 |  3,037 |   113,028 | 50.83% | 50.29–51.14% |           50.78% |                            52.99% (214) |
| Full Brown    | 136,859 | 74,848 | 1,734,615 | 51.59% | 51.46–51.66% |           51.58% |                         57.25% (19,279) |
| Voynich       |     135 |     71 |     2,080 | 51.40% | 50.55–53.17% |           51.53% |                             58.00% (30) |
| Joined        |      39 |     23 |       861 | 50.87% | 50.32–51.43% |           52.28% |                             54.35% (10) |

The spelling comparison pools training witnesses by the middle word's first and
last signs, including the word itself. It can retain nearly all the same
evidence if a spelling is distinctive. In the last column both distance-two
counts must also be positive. There the pooled scores were 52.99%, 57.04%,
56.67% and 69.57%, respectively. Credit includes ties throughout. On the main
manuscript reading there were only 25 distinct decided comparisons in this
stricter subset, yielding 30 occurrence decisions. The small advantage over
spelling there does not carry across readings.

## What if we observe just the signs facing the center?

Return to the **four** witnesses. Keep the middle word and use the left word's
final sign and the right word's first sign, preserving extended EVA signs. Pair
matching is now exact only at that resolution. Use the same pooled center
comparison as above.

| Text          | Decided cubes / tested | Credit |        Range | Pooled center | All eight training cells positive |
| ------------- | ---------------------: | -----: | -----------: | ------------: | --------------------------------: |
| Small English |      130,976 / 153,793 | 51.21% | 49.40–52.37% |        50.53% |                            51.15% |
| Full Brown    |  1,817,908 / 1,830,756 | 54.54% | 53.90–55.97% |        54.47% |                            54.55% |
| Voynich       |          5,970 / 7,121 | 49.42% | 44.91–55.03% |        48.12% |                            47.86% |
| Joined        |          4,269 / 5,064 | 53.19% | 44.98–56.88% |        47.82% |                            52.01% |

The English views cleared the planned comparison against half and the pooled
center. Only the joined reading did so in the manuscript. Require the two center
words to have **identical** first and last signs and manuscript credit falls to
35.86% and 48.40%. No English cube qualified there. The apparent advantage
depends on which Mass distinctions we retain.

Ranges use the five document-disjoint English samples or the five held folds
within a larger text or transcription. Training overlaps across folds. The
readings share a manuscript and small samples reuse parts of full Brown. The
outcome measures recovery of observed configurations. Crossings can also be
valid. Nothing here grades the acceptability of constructed sentences.

## Reproduction

Use the [shared inputs](../README.md) and run from the repository root.

```sh
python3 -m unittest ai.training.voynich.construct.conditional.dependencies.test_cross
python3 -m ai.training.voynich.construct.conditional.dependencies.cross
python3 -m ai.training.voynich.construct.conditional.dependencies.swap
```

Sum wins plus half the ties and divide by wins, losses and ties combined within
each view and slice. Columns ending in `2` record double credit for the spelling
control and paired gains and losses against it. `largest` counts sets in the
largest single comparison. `decided` counts distinct choices per fold excluding
ties. In [examples.tsv](examples.tsv), numbered columns label the alternatives
in each position. The first four training counts multiply to give the vote for
even parity, the remaining four for odd. The last two columns give held quartet
counts. Only training differences select these rows.
