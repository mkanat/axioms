# Discovery and independent use of the new origins

This is the implementation protocol for the [outline](plan.md). I used
development to decide the exact order of comparisons. The first rehearsal
predated the cleanup of style markup from a few description rows. Those results
are superseded. All figures and instructions here use
[the cleaned descriptions](../../corpus/descriptions/files.md).

## Working article groups

Take [the prepared rows](prepare.py), with no page names, link labels,
dictionary entries or category assignments. Keep one article per opportunity
even when the description was used before. Fold case before comparing words.
Assign IDs in order of first appearance. The vocabulary file includes the
reserved training fifth for consistent numbering. An ID for an unseen spelling
carries no observations or eligibility information beyond its letters. The
writing test uses a distinct vocabulary for additional spellings.

A page must have a first prose paragraph P with 1–2,048 positions and a
description D with 1–64 positions to supply evidence. Punctuation takes a
position. Take the zero-based article ordinal in the release order modulo five.
Let A use remainders 0 and 1, B use 2, C use 3, and R use 4. Release order often
groups topics, so interleave the article groups. No independence of templates,
editors or topics is assumed.

| Article group | Use                                                                                            |
| ------------- | ---------------------------------------------------------------------------------------------- |
| A             | Direct alignments, elect the first partners                                                    |
| B             | Direct alignments, realign using partners from A, elect again on A and B                       |
| C             | Direct alignments, realign using partners from A and the qualifying additional partners from B |
| R             | No discovery. After fixing the inventory, check use there, then study writing on new articles  |

Use the same group assignment within **development** for a small rehearsal and
within **training** for the full discovery. At no point does discovery require a
separate test article. Later writing experiments may use development for
additional decisions and must freeze before the shared test.

## Positions at an origin

[Align](align.cpp) a single alphabetic Mass of at least two letters occurring
exactly once in each row. A changed origin in a later round can instead have one
through three words on each side. Each of its full spellings must occur exactly
once in its respective row.

A candidate X is one through three alphabetic words in P with at least two
letters altogether. Each word must be absent from all of D. A candidate Y in D
has the corresponding restrictions with P and D exchanged. We require neither
script nor natural language tags. These are mechanical tests of the case-folded
Masses.

For each anchor, record every X and Y at the following displacements.

- For X, measure the signed distance to the anchor from its nearest end, one
  through four positions to the left or right. An immediately preceding word is
  at −1.
- For Y, require −1 or +1. The pair of displacements is one of 16 possible
  arrangements. The origin itself can consist of several Masses, so the nearest
  end on **both** intervals defines each displacement.
- Keep the article, both intervals, the arrangement and the **first Mass of the
  D origin**. Treat origins starting with the same Mass as one identity for
  counting variation. Extending an origin to its right adds no extra identity.
  Several articles may exemplify one identity. Several identities may occur on
  one article.

## Which correspondence wins?

Keep pairs supported on at least two articles. For each pair select the
arrangement with the greatest number of distinct origin identities. Then prefer
the one on more articles. At residual ties, take the earlier arrangement,
considering negative Y before positive Y, then negative X before positive X,
then smaller absolute displacement.

Record A(X) and B(Y), the numbers of eligible articles containing X in P and Y
in D respectively, including unaligned uses and uses in both rows. These are
counts, independent of the names of the article groups. Each article contributes
once to each count it qualifies for. Let N be the number of articles witnessing
the selected arrangement. [Compare](elect.hpp) candidates by **N / (A(X) +
B(Y))**. This asks how often the pair occupy this particular set of positions,
relative to how often we saw the two expressions. Use integer cross
multiplication. Break a tie by more different origins in the selected
arrangement, then more origins overall, then more articles supporting any
arrangement. Decline residual ties.

For each X and each width of Y, choose the highest-ranked Y and repeat in
reverse for the same widths. Require both choices, at least three supporting
articles in total, and at least two articles and two origins for the selected
arrangement. These last checks follow the elections. A strong unqualified rival
can stop a proposed winner. The widths matter because a longer X contains each
of its words.

In early development, counting variation alone found some informative choices
such as `attorney` and `lawyer`. It also proposed `is a` for `American`.
Counting opportunities makes it harder for ubiquitous words to take a place
regardless of what else they accompany. This is a testable choice. Here are the
[controls](discover.py).

| Ballot       | Ranking                                                                                                                           |
| ------------ | --------------------------------------------------------------------------------------------------------------------------------- |
| fraction     | N divided by the two article counts above                                                                                         |
| joined       | Same denominator with all aligned articles, pooling displacements                                                                 |
| anywhere     | Same denominator with all paired articles, including unaligned uses. No positional tiebreaker                                     |
| ordered      | Distinct origins in one arrangement, all origins, then all aligned articles                                                       |
| varied       | All origins, then all aligned articles                                                                                            |
| same         | N, then all aligned articles                                                                                                      |
| articles     | All aligned articles alone                                                                                                        |
| oneway       | As fraction, allowing the chosen Y to prefer a different X                                                                        |
| two or five  | As fraction with thresholds (2, 2, 2) or (5, 3, 3) for articles, overall origins and both articles and origins in one arrangement |
| unrestricted | As anywhere on every recurring candidate with no additional threshold                                                             |

All ballots start with the same recurring **aligned** candidates at a given
depth. Thus even the anywhere control asks a narrower question than an open
search of the vocabulary. Only fraction provides the new origins. Alternative
ballots compare choices given the inventory at each depth.

## Iteration

1. P1 keeps all literal alignments on A, B and C.
2. P2 adds observed positions on B and C using origins elected by fraction on A
   alone.
3. For P3, first consider A and B together. Compare the choices with literal
   origins only to those adding the P2 alignments on B. Use an additional origin
   on C **only** if it became eligible with the changed alignments and had been
   elected neither on A nor in the combined literal vote. Thus introducing more
   pages by itself cannot license this third step.

At each depth combine the observations, count and elect from scratch. A pair may
leave the inventory. In the output ledger, `pass` denotes first election at
depths 1–3, zero for never. The separate `chosen` field records the final
decision. Additional counts record distinct articles, origin identities,
arrangements, marginal article counts, selected arrangement and unaligned joint
frequency. The [synthetic example](test_discover.py) gives three successive
discoveries with every change required. Development had 129 direct proposals and
142 after adding the two changed alignments. Only 63 placements could be added
at the third step and no further winner changed.

## Reserved observations

Before reading the fifth group for the following checks, save the discovery
outputs. [Ask](reserve.cpp) which pairs co-occur in new articles and which
support alignments using **literal** origins there. For each selected pair
record the number of articles with an alignment, a new origin, a new
arrangement, and a witness with both new. Here new means outside the prior
placements for this exact X and Y, including the changed alignments. Repetition
of a description on another article remains possible.

The main positional comparison counts different elected pairs whose **selected
arrangement** receives at least one literal confirmation in R. Compare reversing
each displacement and both at once. Assign each pair the arrangement chosen by
every _other_ pair of the same two widths with its number of training articles
in the same power-of-two band. Report the exact mean under that reassignment on
groups with more than one member. Separate unequal forms whose concatenated
spellings each contain at least four letters and share no run of three. Also
keep pairs involving multiple words and pairs requiring a later round separate.

Keep the reciprocal and comparison choices on the **same** questions when they
disagree. Hold X and the width of Y fixed, or Y and the width of X. Measure
gains and losses of pairs having a witness, as well as total article
confirmations. Repeat on strict spellings, on rivals within twofold in total
joint frequency, and where the other choice has strictly higher frequency
relative to both opportunities before considering position. Report gains and
losses in coverage between elections separately. Multiple questions can share a
page. The companion [Meaning checks](checks/) compare independent lexical
judgments, including disputed choices with shared endpoints. These are three
different questions of confirmation, placement and relationship between
meanings.
