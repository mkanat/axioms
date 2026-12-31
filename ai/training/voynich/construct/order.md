# Where can a word go?

[Overview](README.md) · [Original training engines](engines.md) ·
[Order test plan](order_plan.md) · [Unspaced lines](spaces.md)

## Two supplied words

Take an adjacent pair of different words in the withheld line. Suppress
everything else about their placement. Require **both** orders of the two whole
words to be absent from training. The recorded order is the answer.

For `X Y` compare the ending of X with the beginning of Y. The two-sign rule
takes the last two EVA units of X and the first two of Y, or the whole word on a
shorter side. Count training contacts between these two parts and divide by the
smaller of their two occurrence counts in the appropriate roles. An unseen
contact gets zero. This is the normalized comparison in
[ordering](../../ordering/orders.py) applied to different parts of the two
words. The reverse comparison sees the other two parts.

| Test on 14,897 pairs of known words                           | Recorded wins | Reverse wins |   Ties | With half ties |
| ------------------------------------------------------------- | ------------: | -----------: | -----: | -------------: |
| More distinct signed distances in that direction, whole words |         2,022 |        1,664 | 11,211 |          51.2% |
| Any two-sign contact                                          |           890 |          424 | 13,583 |          51.6% |
| Two-sign counts                                               |         8,383 |        6,137 |    377 |          57.5% |
| Normalized two-sign counts                                    |         8,858 |        5,735 |    304 |          60.5% |
| Two-width excess vote                                         |         6,741 |        3,229 |  4,927 |          61.8% |

The normalized comparison had more wins than losses on 92 of 100 folios. When at
least one word was itself missing from training, it gave 4,698 wins, 3,008
losses and 272 ties. These are occurrence counts, so an often-repeated pair can
matter several times. [All methods](results/orient.tsv)

The last rule is a separate experiment. In a training line of `n` words each
ordered pair of distinct occurrences has chance `1/n` to be adjacent in that
direction after uniform rearrangement. Each word has the same chance of
occupying a specified endpoint. For each kind of boundary, sum these
expectations across training. Give one vote for an excess over expectation,
minus one for a deficit, zero for equality. Repeat with both one and two signs
at each side. We use the signs of these differences, with no fitted weights.
[Definition and checks](columns.py)

## Entire word inventories

The [original order solver](../../ordering/README.md) tries all arrangements of
four to eight alphabetic words. Reject the case if a contiguous training window
already has that inventory in any order. Replace the English terminal
punctuation by the locus boundary. All methods in this table receive the same
1,616 bags. Repeated words keep their multiplicities. Each different winning
order receives an equal share.

| Method                                                            | Sole correct | First-place credit |
| ----------------------------------------------------------------- | -----------: | -----------------: |
| Uniform order                                                     |            0 |              13.45 |
| Original signed distances among words                             |            2 |              17.71 |
| Original signed distances with both ends                          |           11 |              29.61 |
| Original normalized three-word placements, then pairs             |           16 |              36.61 |
| Original normalized pairs alone                                   |           26 |              47.07 |
| Original rare-word transfer by first two letters                  |           45 |              51.49 |
| Projected two-sign contacts                                       |           59 |              81.32 |
| Two-width excess vote                                             |           40 |              86.82 |
| Excess vote plus whole-word contacts and positions from both ends |           65 |              91.11 |

The normalized rule tries to avoid the weakest witness first. Compare sorted
lists of strengths starting at the weakest, retaining all ties. On the joined
reading the two-sign rule earned 85.55 against 37.06 from the original
three-word-then-pair rule, on 1,883 eligible bags. The corresponding figures on
the two held-out quires were 13.96 against 5.27 on M and 9.79 against 5.54 on T.
[Solver results](results/existing-order.tsv)

### Why a high rank and a low exact score can coexist

A [second enumeration](order.py) includes all lines of three through ten words,
with no alphabetic or copying filter. It counts the full distribution of scores
by appending one word at a time to every smaller subset, retaining the last
word. Identical copies are removed from the permutation counts by their
multiplicity. Give each line the fraction of orders scoring below it plus half
the fraction tied with it. An uninformative score gives 50%.

| Evidence                                             | Mean rank | Sole correct among 2,980 | First-place credit |
| ---------------------------------------------------- | --------: | -----------------------: | -----------------: |
| Whole-word contacts including ends                   |     61.7% |                       16 |               59.2 |
| Any contact of two-sign parts                        |     59.2% |                        3 |               47.4 |
| Two-width excess vote                                |     82.5% |                       90 |              147.8 |
| Vote plus whole-word contacts and absolute positions |     83.7% |                      121 |              154.7 |

Uniform first-place credit was 38.3. Of the 121 sole correct answers in the last
row, 109 were three to five words long and just one was eight or more. At ten
words the mean rank was 90.2%, with **zero** sole correct answers in 608 lines.
There can still be hundreds of thousands of better alternatives. Equal weighting
of folios gives an overall rank of 81.9%. Fix both end words and rearrange three
to ten internal words instead, and the corresponding line-weighted mean is 77.0%
on 3,381 cases. [By length and reading](results/order.tsv)

## What survives stricter controls?

Exchange adjacent, distinct internal words in a held-out line, now retaining the
outside neighbors. On 16,245 cases where neither order had been seen, the
two-width rule won 8,848, lost 2,987 and tied 4,410. This includes the two other
boundaries affected by a swap. It is a different question from ordering an
isolated pair.

When both words agree in their first two and last two signs, this rule must tie.
Of 325 such exchanges, whole-word contacts gave 62 wins, 63 losses and 200 ties.
Mixed word and sign evidence gave 103, 98 and 124.

Take two nonoverlapping windows `A X B` and `C X D` on one folio. Swap B and D.
Every immediate word pair across the two windows still occurs the same number of
times. Restrict to interior windows with four different outside words, with none
of the four complete triples seen in training. On 21,863 comparisons, support at
distance two gave 3,830 wins, 3,704 losses and 14,329 ties. Co-occurrence
anywhere in a line gave 4,507, 3,989 and 13,367. The two-width vote at distance
two gave 5,027, 5,201 and 11,635. The small whole-word advantage could be
explained by co-occurrence. These windows participate in multiple comparisons.
[All controls and distances](results/context.tsv)

## When spelling changes, does placement change?

The [original Mass comparison](../../mass/README.md) uses one withheld slot per
alphabetic spelling. Both alternatives are given and must be assigned once each.
It finds forms with a common beginning of at least three letters and different
tails of up to three. Require ten other examples after removing the queried
forms. The columns rule compares the directions of the two groups of example
forms relative to the exact signed neighbors of the two slots.

| Cases                                  | Rule                                      |  Wins | Losses |  Ties |
| -------------------------------------- | ----------------------------------------- | ----: | -----: | ----: |
| All 3,579 form assignments             | Columns                                   | 1,433 |    881 | 1,265 |
| Same                                   | Scramble which side an example represents | 1,171 |  1,164 | 1,244 |
| Neither form observed, 474 assignments | Direct positions                          |     0 |      0 |   474 |
| Same                                   | Columns                                   |   150 |     77 |   247 |
| Same                                   | Scrambled                                 |   112 |    116 |   246 |

This is a way to use changes in Mass to infer something about Mobility, even
without knowing either word. On the joined reading the last two rows gave 137
versus 84, and 112 versus 112. On the smaller M comparison the scrambled control
did about as well. [Assignment counts](results/units-assign.tsv)

The [original ending constructor](../../mass/generate.py) asks a harder
question. Reveal the shortest training word of four or more letters at the start
of the target word, with the two slot neighbors. Of 2,185 eligible new
spellings, signed positions completed 110, the visible last letter alone 108 and
reversed positions 99. This offers little evidence of an additional advantage
from exact word context. [Completion counts](results/units-tails.tsv)

### Is this evidence for inflection?

We also [tested](edits.py) additions and replacements of up to two letters at
either end of a shared host of length at least two. A host is just the unchanged
string. Each trial uses two nonoverlapping placements on the same folio,
assigning two different neighboring signs to the two forms. Exclude both tested
forms from demonstrations and require three or more other hosts. Compare
proportions at each neighbor, taking one vote per host for each sign.

With half ties, suffix changes assigned the right neighbors correctly 66.0% of
the time. Rotating the second member of each demonstration onto a different host
gave 65.8%. Prefix changes on the left gave 74.9% and 74.8%. Even the striking
case of adding `y`, with 2,793 wins against 771 losses and 11 ties, gave 2,792
wins against 776 losses and seven ties after the rotation. Keeping both exposed
signs identical left 50.8% for suffixes and 49.8% for prefixes. The visible part
of the form carries information. Evidence for a specific relationship between
the two versions of a host is much weaker. [Grouped results](results/edits.tsv)
· [Individual changes](results/changes.tsv)
