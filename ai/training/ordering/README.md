# Construct a row from unordered words

Given only `wrong he wondered he it had played if`, the Brown experiment returns
**he wondered if he had played it wrong**. Both occurrences of `he` survive.
Neither `played it` nor `it wrong` ever appeared side by side in the training
rows. The positions of the other Masses constrain where `it` can go.

After preparing the [shared data](../corpus/README.md), run from the repository
root.

```sh
python3 -m ai.training.ordering.run brown --bag wrong he wondered he it had played if
python3 -m ai.training.ordering.run brown
python3 -m ai.training.ordering.run books
python3 -m ai.training.ordering.test_orders
```

`--bag` takes four to eight alphabetic words. It shows up to three tied best
orders per rule and the evidence for the first. Use `--examples` on a corpus run
to see actual and proposed orders. `--split dev` selects development rows.

## Evidence and decisions

[Similarity from Symbols](../../symbols.md) supplies signed positions, Start and
End Entities, counts in alignment columns, and joint positions relative to
multiple origins. This experiment adds an explicit rule for comparing whole
orders.

1. For each training row, mark Start and End and record which signed distances
   occur. An order satisfies a pair when its displacement is in the paper's
   $M(A,B)$. Prefer orders that satisfy the most pairs, counting each pair of
   occurrences once. In the unsigned control, either sign qualifies. In the
   strict adjacency control every consecutive pair, including the two
   boundaries, must occur somewhere.
2. For adjacent pairs and three consecutive Masses, also count witnesses. A
   middle Mass must satisfy both neighboring origins **in the same occurrence**
   for a triple to count. A pair anywhere else in the corpus can support a
   different part of the proposed row.
3. To compare a common arrangement with a rare one, divide its count by the
   fewest occurrences of any participating Mass. This is the fraction of
   occasions on which that least frequent Mass appears in the specified
   arrangement. This can give a single coincidence involving a rare Mass full
   support. An absent Mass gives zero support. The raw controls skip division.
4. For a proposed order, sort its triple supports from smallest to largest.
   Prefer the larger first difference. This minimizes the number of completely
   unsupported placements, then improves the weakest surviving evidence. Resolve
   ties the same way on pairs. This is the **direct** rule. Pair-only controls
   skip the triples.

[The solver](orders.py) compares every ordering exactly, using one bit per
permutation of occurrences. All ways of swapping identical occurrences count
equally, so each distinct winning string gets the same share of the credit.
Tests check the ranking against a direct enumeration. The factorial cost limits
this experiment to short rows.

## What held up on new text

Train separately on Brown and Books. Case-fold, remove a terminal period,
question mark or exclamation point if present, and keep every other training
symbol. For evaluation, require such a terminal mark and four to eight purely
alphabetic words with no other tokens. Collapse identical target rows. Remove a
bag if any permutation occurs contiguously inside any training row. This
excluded four Brown and six Books bags. The remaining rows include fragments.
One of the two held-out books is by Austen, who also appears in training. Pass
only sorted words to the solver. The order of the originals enters scoring and
the coverage breakdown.

Exact recovery gives one point divided by the number of tied winners if the
original is among them. Position recovery averages the fraction of all word
slots correctly filled over the same ties. Abstentions get zero for both. Chance
gives every permutation equal standing.

| Evidence                  | Brown exact, 279 rows | Brown positions, 1,732 | Books exact, 467 rows | Books positions, 2,795 |
| ------------------------- | --------------------: | ---------------------: | --------------------: | ---------------------: |
| Chance                    |                 0.88% |                 16.48% |                 0.97% |                 17.01% |
| Most unsigned distances   |                 2.53% |                 17.87% |                 2.19% |                 18.14% |
| Most signed distances     |                 9.81% |                 23.24% |                 8.19% |                 23.73% |
| Signed with Start and End |                10.97% |                 25.28% |                10.67% |                 25.81% |
| Strict adjacency          |                 3.90% |                  6.91% |                 5.30% |                 12.72% |
| Most observed adjacencies |                 9.19% |                 24.78% |                11.01% |                 26.68% |
| Raw pair counts           |                16.67% |                 31.00% |                24.34% |                 40.69% |
| Raw triples then pairs    |                20.07% |                 36.75% |                32.01% |                 46.92% |
| Normalized pairs          |                21.03% |                 37.41% |                32.69% |                 48.37% |
| Direct                    |            **21.51%** |             **38.79%** |            **33.19%** |             **49.16%** |

Unsigned evidence always ties an order with its reflection. Requiring every
adjacency gave at least one order on only 68 Brown and 204 Books rows. The
original survived on 34 and 129 respectively. Repeated evidence mattered. The
extra benefit of triples was small once pairs were normalized. Direct gave 56
and 154 uniquely correct orders, increasing to 60 and 155 points with ties. It
worked much better on short rows.

| Direct exact credit                            |     Brown |    Books |
| ---------------------------------------------- | --------: | -------: |
| Four words                                     | 22.5 / 48 |  43 / 84 |
| Eight words                                    |  3.5 / 66 |  16 / 83 |
| Repeated Mass                                  |    2 / 21 |   7 / 29 |
| Every original adjacency witnessed             |   21 / 34 | 76 / 129 |
| Known words but missing at least one adjacency |  32 / 186 | 67 / 273 |
| At least one unseen word                       |    7 / 59 |  12 / 65 |

The final three rows partition each test set. For example, the Brown training
rows contain no `gaped`. It still reconstructs `i gaped at her`, supported by
1,123 examples of Start followed by `i` and eight of `at her` followed by End.
This tells us where the supplied unknown can fit. It does not establish its
Meaning.

## Can other Masses supply the missing positions?

Replace the evidence for words seen at most five times with evidence from
alphabetic words seen more than five times. Align on any such word, exact
agreement of the sets of most frequent neighbors on both sides (role), the first
two letters or the last two letters. Recompute pair and triple counts using
these alignments. Return the supplied words in the winning order. Role alignment
cannot supply evidence for a wholly unseen word, which has no neighbors on
record. It can still change the positions of other rare words in the same bag.

| Evidence  | Brown exact on 129 rare rows | Books exact on 146 rare rows |
| --------- | ---------------------------: | ---------------------------: |
| Direct    |                           13 |                         31.5 |
| Any       |                         14.5 |                         30.5 |
| Role      |                           12 |                           33 |
| First two |                           12 |                           32 |
| Last two  |                           16 |                           25 |

We compared counts, normalizations, transferred positions, and rarity cutoffs of
0, 1, 5 and 100 on development data before scoring the test rows. Last letters
helped Brown, but the improvement did not generalize to Books. With an unseen
word, exact credit rose from 7 to 10 on Brown and fell from 12 to 8 on Books.
For example, the transfer changed `her name was mollie` to
`mollie was her name`. Both make sense.

## Ambiguity and failure

There are 466 distinct bags for the 467 Books targets. Both
`thought alice to herself` and `alice thought to herself` actually occur. The
supplied words alone cannot distinguish which was written. Other errors are
genuine construction problems. For `the dog ran quickly`, Brown prefers
`quickly ran the dog`. The triple `the dog End` occurred three times against one
`Start the dog`. Each order has three other unsupported triples. Local witnesses
alone permit awkward global combinations.

There is also a precise limit on using local evidence. Consider
`a b x a b y a b` and `a b y a b x a b`. Both have the same multiset of
consecutive pairs and triples, including boundaries. Any training corpus will
give the two orders equal scores under the direct rule. A distant origin can
distinguish them. In the first row `y` is at +3 relative to `x`, in the second
at −3. In a [controlled test](test_orders.py) with only the first row observed,
signed distances select it uniquely and the local rule ties the two.

## Two exploratory checks after looking at the test results

The `extended` rule breaks direct ties by counting all signed agreements,
including Start and End. Tied rows fell from 81 to 36 on Brown and 52 to 24 on
Books. Exact credit rose from 60 to 61 on Brown and stayed at 155 on Books. The
extra evidence discarded the original outright on two Brown rows and one Books
row. Resolving 73 ties yielded one additional point.

A second check after seeing `will you not sit down` become
`you will not sit down` gave the solver the actual terminal mark. Restrict the
Start or End counts to training rows bearing that same mark, leaving all
interior evidence unchanged. Run
`python3 -m ai.training.ordering.marks --examples` on Books. Giving the mark to
either endpoint alone left question recovery at 10/37. Giving it to both reduced
that to 8/37, with 5.75/47 exclamations against 11/47 originally. Periods barely
changed, from 134 to 134.5/383. Splitting evidence by the mark did not reliably
resolve order. These small groups come from two works and include dialogue
fragments.
