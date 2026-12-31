# One free position in an ending

Can a Collection on either side of **one differing Mass** improve an open
completion? In
[Alignment of Collections](../../../../symbols.md#alignment-of-collections),
intervening positions need not be the same to support an alignment. Here the
lengths stay equal. The writer must locate the opening for a difference and
choose the next Mass or six positions. No alternatives, missing position or
desired length are supplied.

## Which alignments qualify?

Number positions backward from the next one, beginning at 1. Start at each
[visible cut](../../files.md). Let W be the width of the
[longest exact ending](../../literal/plan.md) in training. Seek the longest
ending of length L matching a single training occurrence at every position
**except one**. Require L ≥ W+2. Thus K = L−1 agreeing positions beat W. The
disagreement must be at a distance d in the range 1 through W+1. Otherwise a
longer exact ending would exist.

Keep all maximal occurrences preserving the last Mass (d ≥ 2). The preceding
Masses can vary between their proposed occurrences. Several placements of the
difference can support one reply. Each training occurrence has one vote. Among
the maximal placements take two decisions.

- **Main**, for six positions, keeps the most frequent continuation of six or
  through earlier End.
- **Firm**, for one position, takes the most frequent Mass. Use it only if K
  beats W by at least two or the first Mass has at least two witnesses. For any
  remaining columns, restrict to the surviving rows and repeat the vote.

Break each tie by the earliest supporting training position. On a missing or
unused decision, fall back to the corresponding whole or column vote from One.
Each opening has its own answer, including positions immediately before End. No
heading, link, article ID, number of positions left, later text or other request
informs the vote. The votes depend only on the given prefix and training
paragraphs.

## Which positions can be searched?

The following budget applies **before** counting. Try minimum lengths m in order
from W+2 through 32, stopping before running out of visible positions. Within
those m Masses consider two disjoint contiguous Collections of widths 1, 2 or 3.
A single disagreement can affect at most one of the Collections, so every
possible alignment must be in at least one of their occurrence lists. A
Collection containing an unseen Mass has an empty list.

For each m find the minimum sum of the two list sizes. Split the positions at
each possible boundary. On each side find the least frequent Collection. Keeping
only the longest eligible Collection at each edge suffices because any extension
of a Collection has at most as many witnesses as the Collection itself. Every
pair of disjoint Collections admits such a split.

Use the first m with a minimum sum of **at most 1,024**. Inspect both lists,
taking only rows with one mismatch at that or a greater length. Skip a
second-list row already in the first. Extend each match backward to its first
boundary or second disagreement. The extension itself has no arbitrary width
limit. A skipped shorter match could matter if there is no qualifying longer
one. Keep the literal comparison when nothing qualifies. Record the chosen
minimum at each opening and count both search and answer coverage.

## Why these decisions?

These comparisons followed the [earlier development findings](../plan.md) with
one required specific origin. That approach can miss a longer Collection when
the chosen origin fails to align. In a cost check over 135,182 full-size
development cuts, pairing two short Collections with a larger 2,048-site budget
permitted an exact search starting at W+2 at 55.5% of openings, W+3 at 70.8%. We
chose a smaller budget and allowed extensions of the minimum to reach more
openings. We have no results yet for what the one-free-position writer can
recover on those pages.

The small 75,452-cut rehearsal made 19,938 assignments preserving the last Mass.
Taking these votes unconditionally gained 1,212 and lost 1,301 next positions
relative to One, but gained 318 and lost 36 complete sixes. The firmer condition
at +1 gained 934 and lost 678. These observations motivated the two primary
comparisons. Rehearsal and development measurements are separate from the unseen
evaluation.

## Controls and decisions after development

Count every cut using the fallback. Report paired gains and losses, pages ahead
and behind, the effect of a single opportunity per article, shared passage
screens and outcomes on alphabetic positions. Examine unseen combinations
separately for the author and the proposed writings. Six exact Masses from an
earlier row must themselves have occurred. The join across the cut can still be
new. Compare with Three, the selected literal controls and the following
alternatives from the [predeclared list](select.hpp).

- **Outside** requires d = W+1, so all W last positions survive. **Inside**
  requires 2 ≤ d ≤ W. **Last free** requires d = 1. In each case repeat the
  maximization of L under that requirement. **Longest first** keeps the largest
  d among the longest matches preserving the last Mass.
- **Deep** requires at least two extra agreements, **wide** at least three and
  **repeated** at least two votes. **Fragile** changes only a tied literal
  choice or one with a single vote. Apply each condition to the same main
  ballot.
- **Confirmed** requires at least two votes constituting a strict majority, or a
  deep ballot where the literal is fragile. **Strict** requires no top tie and
  either confirmed or wide evidence.
- **Repair** and **selective** use Firm or Strict respectively but can also
  offer a reply after an unknown last Mass, relying on Last free there.
  **Carry** uses Firm, otherwise Last free if its width beats the main one and
  it has at least two extra agreements.

For a possible direct interface, take the best of these fixed first and whole
decisions by the development totals against the corresponding **selected
literal** reply as fallback. Freeze any additional rule separately before
opening the unseen answers. Retain both primary comparisons regardless. Test
realigning after generated positions separately from exact author-supplied
prefixes. Seeing a plausible answer alone cannot establish a shared Meaning.
