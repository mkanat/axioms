# What can we write without seeing the question?

[Overview](README.md) · [Initial plan](plan.md) · [Rules](rules.md) ·
[Later experiments](followup.md) · [Reproduction](reproduce.md)

The constructor received only the training lines. We saved its ranked lists and
[checksums](forecasts.sha256) before looking up any confirmations. A spelling,
pair or triple had to be absent even as a complete unit inside a longer training
line. A spelling could still occur **within** another spelling. We count one hit
per distinct output per held group. A hit can have several occurrences. Each
comparison below uses the first 1,000 outputs per group unless otherwise stated.
No answer had to be supplied to the program first.

## New spellings

Try all cuts `L | R` of words in training. When we have `L b`, `a b` and `a R`,
propose `L R`, requiring at least two partners on each side. A witness is one
different inner join `a b`. Use the best cut for each proposed spelling. For
example, [`dchedar` has 748 witnesses at one cut](README.md).

| Selection rule                            | Confirmed of 5,000 | Recorded occurrences | Expected after rearranging each recorded word | Expected with end letters fixed |
| ----------------------------------------- | -----------------: | -------------------: | --------------------------------------------: | ------------------------------: |
| Product of part frequencies               |                148 |                  169 |                                         117.6 |                           121.9 |
| Product of partner counts, with a witness |                153 |                  177 |                                         219.4 |                           141.8 |
| Count witnesses                           |                497 |                  605 |                                         275.0 |                           412.9 |
| Also require all signed positions         |                509 |                  617 |                                         273.5 |                           414.7 |
| Instead require every consecutive triple  |                536 |                  648 |                                         252.0 |                           399.5 |
| Require both checks                       |                537 |                  649 |                                         252.1 |                           399.8 |

There were 5,204 distinct withheld spellings new to their respective training
texts. At budgets of 100, 1,000 and 10,000 per group the final rule confirmed
75, 537 and 2,044. At 10,000 the local check alone confirmed 2,047. Requiring
the entire matrix after checking triples added very little. At 1,000, 215 of the
537 hits occurred on at least one line free of the marked uncertainties.
[Counts for every list](results/open.tsv)

On joining uncertain spaces, 540 of 5,000 proposals passed observation. On
withholding quire M the rule confirmed 50 of 1,000 and on T it confirmed 164. On
M the 78 observed occurrences fell below the fixed-end expectation of 111.1. The
strong pooled result does not hold equally well everywhere.

### Does an ordinary letter chain do as well?

**On Voynich it does better.** Count how often each sign followed the previous
few signs, and list the most probable spellings that never occurred. We
[planned the comparison](chains_plan.md) before running it. The length of the
chain and its weighting were chosen inside the training folios. On Voynich that
always gave three previous signs, counting every occurrence of a word. English
nearly always chose four, counting each distinct spelling once.

| Confirmed of the first 5,000           | Voynich | Equal-size English |
| -------------------------------------- | ------: | -----------------: |
| Exchange with both checks              |     537 |            207–224 |
| Letter chain                           |     693 |            108–135 |
| Exchange proposals ranked by the chain |     741 |            175–248 |

The chain won in all five Voynich groups, on the joined reading by 707 to 540,
on quire M by 92 to 50 and on T by 213 to 164. Its confirmed spellings also
depend less on having the right letters. They occurred 837 times, against 238.7
expected with the end letters fixed. For the exchange that was 649 against
399.8. All four chains that look back two or three signs beat the exchange,
whichever way they were weighted.

[Similarity from Symbols](../../../symbols.md) supplies the alignment behind the
exchange. Ranking the results by their number of witnesses was
[our own choice](rules.md), and that ranking is what the chain improved on.

In English the exchange won in all five samples. One possible reason is that
English words often reuse whole parts, which the exchange can find. In Voynich
the few signs just before were a better guide. We have not tested that
explanation, and the result does not tell us why the Voynich words were written
that way.

The exchange still adds a little. Take its first 10,000 proposals and rank them
by the chain. The first 1,000 per group then confirm 741, more than either
alone, with a gain over the chain in every main group. Quire M showed no gain,
at 92 each. [All chains](results/chains.tsv) ·
[Overlap](results/chains-overlap.tsv) · [Choices](results/chains-chosen.tsv) ·
[Program](chains.py)

## Joining larger Collections

Try the same rectangle at the space between two words. Now join two pairs by
their common middle Mass. In the following example `okar or` never occurred in
the training material for group `s2`.

- `okar al` occurred on f86v6.31 and `aiin al` on f54r.12.
- `aiin or` occurred on f101v.20. This supplies one of 1,045 witnesses for
  `okar or`, number 177 on the list after checking the boundary.
- `or aiin` occurred 45 times, including on f10r.4.
- `okar or aiin` was number 33 on the list requiring one proposed pair. The
  held-out line f95v2.3 contains it.

| Construction                            | Confirmed | Frequency comparison | Occurrences | Shuffled within lines | Shuffled with endpoints fixed |
| --------------------------------------- | --------: | -------------------: | ----------: | --------------------: | ----------------------------: |
| New pair from three corners             |       634 |                  564 |         740 |               1,073.0 |                       1,149.7 |
| New pair containing a proposed spelling |         7 |                   16 |           7 |                   6.4 |                           6.7 |
| New triple from two observed pairs      |       127 |                   60 |         133 |                  55.4 |                          69.6 |
| New triple requiring one proposed pair  |        45 |                   15 |          46 |                  22.1 |                          27.5 |
| New triple requiring two proposed pairs |         8 |                    3 |           8 |                  13.5 |                          14.9 |

The controls in the last two columns concern **occurrences**. They enumerate the
expected number of appearances of the selected strings under uniform
permutations. For a pair in a line of length `n`, each ordered pair of different
occurrences contributes `1/n`. An ordered triple contributes `1/(n(n−1))`.
Repeated occurrences still count. See [the scorer](score.py).

One can recover frequent combinations without getting their order right. The
pair list illustrates this particularly clearly. The better-supported extension
is a triple with at least one intact observed pair. Even here the result varies.
For one proposed pair, quire M gave one hit against 2.6 expected with endpoints
fixed. Quire T gave eight against 3.7. The 5,000 proposals on the joined reading
confirmed 37 triples with 37 occurrences against 25.1 expected.

### Can we improve the choice within the list?

After seeing these results, we [reordered](reorder.py) each frozen list of
10,000 without changing any of its members. The [two-width vote](order.md) put
637 new pairs in the first 1,000 per group, against 634 originally. Those 637
had 736 occurrences against 633.1 expected with fixed endpoints. Reading the
vote backward gave 528 hits and 605 occurrences against 816.8 expected. The
two-sign weakest-witness comparison gave 430 hits and 492 occurrences against
381.3 expected. Selecting a more order-specific list need not recover more text.
For triples requiring one new pair the vote reduced 45 hits to 34.
[Reordering results](results/reorder.tsv)

### Can we move a whole interval?

[Align on two outside origins](intervals.py). If `L A B R` and `L X R` occur,
try substituting `A B` for `X` at a different placement. At most one of `L R`
can be a line boundary. The new triple must require an unobserved adjacency. For
a four-word output `C A B D` both `C A B` and `A B D` must be new. Each distinct
exterior and `X` counts once. Rank the results by support, product of component
frequencies or the same two-width vote with support to resolve ties.

| Width of X | Output width |  Available | Confirmed by support | By frequency | By vote |
| ---------: | -----------: | ---------: | -------------------: | -----------: | ------: |
|          1 |            3 | 20,713,067 |                    2 |           40 |       4 |
|          2 |            3 |    377,868 |                    2 |           21 |       1 |
|          1 |            4 | 19,406,423 |                    1 |            0 |       1 |
|          2 |            4 |    199,366 |                    0 |            0 |       0 |

Every column of confirmations uses 5,000 proposals. This form of shared exterior
was a poor reason to prefer a move. [Interval results](results/interval.tsv)

## Complete lines

Use each observed word as an origin. Record the possible occupants at every
signed offset, including Start and End. A line satisfies the full matrix if
**all** its placements have witnesses. The witnesses can belong to different
lines. We also measured how many of the 4,045 new lines of three or more words
pass simpler requirements.

| Cumulative requirement                                    | Recorded lines surviving | Of which at least eight words |
| --------------------------------------------------------- | -----------------------: | ----------------------------: |
| Eligible                                                  |                    4,045 |                         2,680 |
| Only known words                                          |                    1,160 |                           666 |
| Every adjacent word pair observed                         |                       12 |                             1 |
| Also seen as first and last words                         |                       12 |                             1 |
| Each word seen at both prescribed distances from the ends |                       10 |                             1 |
| Every signed position                                     |                        2 |                             0 |

The [marginal counts](results/funnel.tsv) show that absolute positions alone
retain 150 lines, and all internal pair distances without Start and End already
reduce the count to two. The two complete lines were also absent as internal
windows of longer training lines.

### How many other constructions does the matrix allow?

We [counted](capacity.py) every admissible string. Initialize each slot from its
distances to both ends. For every choice at the first remaining slot, intersect
**every** later slot with the signed column it requires. The number of ways to
finish depends only on the remaining sets. Sum over the disjoint first choices,
reusing counts for identical sets. To require a single witness for every
consecutive triple, keep the two preceding symbols as well. Include both
boundaries in that check.

| Level, with training units subtracted | New possibilities across folds | Confirmed | All new targets |
| ------------------------------------- | -----------------------------: | --------: | --------------: |
| Signs making a word, all distances    |                751,887,522,534 |     4,773 |           5,204 |
| Also require local triples            |                  3,838,305,300 |     4,326 |           5,204 |
| Words making a line, all distances    |                  4,375,953,241 |         2 |           4,045 |
| Also require local triples            |                         10,277 |         0 |           4,045 |

For example, at nine words there were 1,209,055,469 new lines allowed by the
matrix, or 331 after the local check. Neither allowed a single one of the 560
held-out nine-word lines. The counts include combinations with repeated words.
They illustrate how little can be concluded from a large set of possibilities
alone. [Exact sizes by length](results/capacity.tsv)

### Can we get there from an observed line?

Start with all observed lines. Change one word at a time while continuing to
satisfy the whole matrix. Keep the observations fixed. The first three layers
added 10,775, 216,507 and 2,026,798 new lines. Here are the two successes.

```text
f37v.23    yto     chol   daiin
           qotchy  chol   daiin
f32r.5     qotchy  qokchy daiin
```

```text
f35v.17    daiin dain  chkaly choly
           daiin dain  chol   choly
           daiin cthor chol   choly
f15v.12    daiin cthor chol   chor
```

Rank by the number of different parents in the preceding layer, then by a fixed
literal tie order. On the main reading the targets ranked 16,458 of 41,982 and
185,564 of 384,999 in their respective folds and layers. They shared their
scores with tens of thousands of alternatives. Joining uncertain spaces moved
the first to rank 8,487, the only complete hit inside any of the initial
10,000-place lists. [Routes, scores and ties](results/trace.tsv)

A second way is to walk from an observed first word along observed contacts to a
final word. This admits 12 target lines. Adding proposed contacts takes the
count to 43. Allowing proposed spellings by
[transferring their neighbors](rules.md) leaves it at 43. The walks can loop. Of
the first 50,000 new lines from observed pairs, 36,329 contained adjacent
repeats. None was confirmed as a complete line.
[Reachability](results/space.tsv) · [Repetition](results/length.tsv)

## The same lines at three scales

One last comparison changes just the Masses. For each of the same lines use
whole words, individual EVA units with one extra symbol for a space, or the EVA
units with spaces erased. Keep Start and End. Require the exact same matrix
condition on all pairs. Each control rearranges existing material. Exclude
controls that left the row unchanged, hence the different denominators.

| All positions witnessed    | Original (4,045) | Reverse word order (4,044) | Reverse the interior word order, retaining first and last (3,895) |
| -------------------------- | ---------------: | -------------------------: | ----------------------------------------------------------------: |
| Whole words                |                2 |                          1 |                                                                 1 |
| EVA units including spaces |            3,322 |                      2,837 |                                                             3,137 |
| EVA units alone            |            3,449 |                      2,917 |                                                             3,240 |

On the 3,895 exchanges of interior words, with spaces present, the character
matrix admitted the recorded order alone 114 times, the changed order alone 71
times and both 3,066 times. Preserve word order instead and reverse the interior
signs of each word. On the 4,044 rows changed, 3,321 original lines passed and
just 164 altered lines did. Adding the local triple requirement left 2,962
originals and three alterations. The text supplies considerable evidence of
internal spelling. The same test leaves much of the word order undecided. Quire
T was harder than M even at the letter level, with 673/1,080 against 712/772
original rows admitted including spaces. [All controls](results/stream.tsv)

Give the continuation engine the first five words' worth of material. At letter
level it sees the corresponding prefix through the final character of word five,
without a trailing space. Of 3,348 actual nonempty continuations, the original
pair walk recovered one complete suffix with whole words and zero with either
representation of letters. [Continuation by scale](results/stream-tail.tsv) ·
[Implementation](stream.py)
