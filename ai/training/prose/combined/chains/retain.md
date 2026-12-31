# Can a change of source lose more than one position?

This is a strengthening of the [direct article bound](history.md), added after
the pilot [timing comparison](reach.md) and the original development run. The
[positional loss measured on training](../../paths/argument.md) has a useful
extension to a growing article.

At an opening let T be the greatest width matched in training, and J in
completed earlier paragraphs or on the left of the **current** opening. A site
in the current paragraph needs at least six further visible Masses. Set U to the
larger width, zero if neither has evidence. Write these quantities with a
subscript for the number of real positions already written. For h new positions
define

```text
D = U₀ + h − Uₕ
```

No width can increase by more than the number of positions added, by projection.
For an occurrence in the open paragraph the distance to the previous occurrence
stays fixed when both ends move back. Thus D starts at zero and can only
increase. It tells us how many positions of the original alignment and newly
written words fail to stay together even at the widest final origin.

## A sharp bound

The direct column writer keeps **D = 0**. Its initial choice has full width.
Both the origin and its newly written Masses can be shifted together. Even a
switch between the two direct proposals, at any timing, gives **D ≤ 1**.

Specifically, assume the writer has a choice. When training wins after k new
positions, Tₖ ≥ U₀ + k. When the article wins, Jₖ ≥ U₀ + k − 1. These hold at
the start by the two rules. After advancing on the same evidence, its width
grows by exactly the number of positions taken. When moving from training to
article we can give up at most one position. When moving from article to
training, J is already at least two because a positive article match has just
grown. Both proposals then require T strictly greater than J to choose training.
This restores the extra position for the induction. These bounds also apply
within each commitment.

One lost position really is possible. Suppose training contains only `a b c d`,
earlier article evidence only `b c e` and the opening is `a b`. The whole
proposal prefers training. Take `c` and ask again. The article now has width two
against three in training, sufficient to choose `e`. After `c e` we still have
`b c e` in evidence, but no `a b c e`. The same opening and column choices keep
training.

## What if the alignment loses written positions?

If D > U₀, no final width covers the h new positions. For h ≥ 6 this happens
**exactly** when the response is missing as a unit from training, previous
paragraphs and the original prefix and fails the
[suffix repetition test](history.md). Indeed any supplied prefix copy of h
positions has distance at least h from its shifted copy and is admissible. A
shorter distance d in the open paragraph must give the overlap in that test, and
any such overlap supplies the aligned occurrence at d. For h below six an
original prefix copy can instead be too close to qualify.

Compute D on the real successes of the fixed and changing decisions and on the
attainable sets of the three families. Count D = 0, D = 1 within the original
width, release of several original positions only, and D > U₀. Also count
successes outside the set attainable by any choice between the direct proposals.
Check the forced inequalities, the overlap equivalence from the independent
counts, and both widths on the independent verification sample. These are
measurements of how much can remain aligned in **some** source. They do not
identify the sites the writer chose.
