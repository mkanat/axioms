# Does the return recover the same positions?

This is a follow-up after the development sample and before any held-out
requests or outcomes. [Similarity from Symbols](../../../../symbols.md)
distinguishes a Mass's position in one observation from the evidence about its
Mobility across observations. Repeated occurrences of one Mass need not occupy
the same position. The [reciprocal writer](../decisions.md) asks whether
switching the roles of the two paragraphs and repeating the operation restores
the original description. Does it undo the same exchanges at the same positions?

## A stricter return

Use the existing paired training rows, blank requests and candidate records. Do
not use reference descriptions. Hold the original paragraphs, candidates,
ranking and forward changes fixed.

Let a change replace the Collection at offset `d` of an old description D. It
takes `w` Masses starting at `x` in the new paragraph in place of `v` Masses
starting at `y` in the old paragraph. In the changed description the
corresponding Collection starts at

```text
d' = d + sum(w - v for changes earlier in D)
```

The inverse takes `v` Masses at `y` in the old paragraph to replace `w` Masses
at `x` in the new paragraph. Its description offset must be `d'`. Compute that
expected list, then independently enumerate movements on the exchanged
paragraphs and the new description. Count the actual choices under the existing
priorities. Check that every expected inverse was available before resolving
conflicts. Each inserted Collection is present at the computed position, the two
absence requirements exchange roles, and each flank retains the same agreements.

Check three mutually exclusive outcomes for every changed description.

1. Every selected inverse has the required positions and widths, and conversely.
   This must restore all of D.
2. D is restored with some different positions or widths.
3. D is not restored.

Also count failures with an expected inverse blocked by another choice, versus
those with only additional disjoint choices. A proposal without changes keeps
its old description and lies outside the return comparison. Repeat counts on all
retained proposals and separately on maximum-width proposals, which alone vote
in the main comparison. Include counts for multiple exchanges and unequal
widths.

For each required inverse left out, locate the earliest selected competitor
sharing a position in any of the three rows. Check that its priority was higher.
Separate advantages in flank agreement, widths and earlier positions, using the
first difference in the priority order. These last counts describe displaced
individual exchanges, including when the words return.

## Why an inverse is always available

Consider the decomposition below, ordered by positions in D. The unchanged
Collections S may be empty.

```text
Before    S0 Y1 S1 Y2 S2 ... Yk Sk
After     S0 X1 S1 X2 S2 ... Xk Sk
```

The two occurrences of each X in the new paragraph and changed description give
the repeated Collection required in reverse. The two absence tests are
symmetric. Y was absent from the new paragraph and X from the old. The allowed
widths, differing outer Masses, immediate neighbors and number of adjoining
agreements are also symmetric. Neither paragraph has changed. Every inverse must
therefore occur among the reverse candidates.

The original moves consumed disjoint positions in each paragraph. Those
positions remain disjoint when the paragraphs exchange roles. The displayed
decomposition shows that all X positions in the changed description are disjoint
as well. Choosing these particular inverses together restores D exactly,
including when replacement widths differ.

The greedy selection can still choose a competitor, or accept additional
disjoint exchanges. If all exact inverses survive, the first additional exchange
must spoil the return. The Mass at its start changes, and a later exchange
cannot reach back to change it again. If a competitor displaces one of the
required inverses, the words might still return by a different route. Thus the
question tested by the return rule is whether the greedy procedure can
rediscover a return from the new observations.

An extra disjoint change also tells us something about the earlier description.
Its repeated Collection occupies a contiguous part of an unchanged S, since it
cannot overlap any inserted X. By the absence rule that Collection is missing
from the earlier paragraph. It was therefore already in D without appearing in
that paragraph. In particular, if D was a contiguous part of its own paragraph,
**additional disjoint changes alone cannot spoil a return**. A failure in that
case requires competition for positions. This consequence concerns whole
Collections, which may be absent even when their constituent Masses all occur.

## A restriction on one exchange

Suppose the words return and one direction selected a single exchange. Then the
other direction must also have selected a single exchange. To see why, compare
the two descriptions from Start, then from End. The rules require a change of
both the first and last Mass of each exchanged Collection. The longest unchanged
prefix and suffix therefore locate the outer boundaries of the changed portion
in both descriptions, even if the widths differ.

If the other direction used several exchanges to restore the words, each would
occupy strictly less of that portion in both descriptions. Each of those
individual exchanges has an admissible inverse in the single-exchange direction,
by the construction above. The wider single exchange could only have won against
all of them by strictly stronger flank agreement. A tie on the flank criteria
would favor the smaller total width. But the flank criteria and total width are
symmetric. On return the single exchange would still outrank every one of the
supposed selections. The greedy procedure could not have made even its first
choice from among them.

With one exchange each way, the unchanged prefix and suffix force the same
description offsets, widths and words. Suppose the paragraph positions still
differ. Each pair of occurrences was available in both directions. The flank
criteria must tie, or the stronger pair would have won both times. All that
remains to decide between them is the order of the positions in the two
paragraphs. The forward winner must be earlier in the old paragraph and later in
the new one. Otherwise the same pair would win in both directions. Thus **both
exchanged Collections must repeat**, with their paired positions in crossed
order. The [implementation](coordinates.py) checks these consequences on each
successful single exchange.

## How the words can return via other positions

The following invented rows correspond to the crossed positions in
[the synthetic test](test_verify.py). Count from zero.

| Row                 | Masses                                                |
| ------------------- | ----------------------------------------------------- |
| Earlier             | Once near the cedar in winter , by a cedar at dawn .  |
| New                 | Now by a birch at dawn and near the birch in winter ! |
| Earlier description | cedar                                                 |

Both pairs have two agreements on either side. One pair is between `near the`
and `in winter`. The other is between `by a` and `at dawn`. The tie rule first
uses the earlier cedar at position 3, paired with the birch at 9. This writes
`birch`. On the way back the first birch is at 3 and its paired cedar is at 9.
This writes `cedar`. Neither of those two paragraph occurrences participated in
the forward exchange.

## Two changes can even move the boundary

Here is another [tested construction](test_verify.py). The symbols a, b, c, x, y
and z stand for distinct Masses. For each row of the table use two unique
flanking Masses on the left and two on the right, identical in the two
paragraphs for that row. Separate successive rows with different Masses in the
two paragraphs. Give the first and last row different outer neighbors as well.
This makes all four exchanges tie at four flank agreements, two on each side.

| Location | Earlier paragraph | New paragraph |
| -------- | ----------------- | ------------- |
| 1        | a b               | x             |
| 2        | c                 | y z           |
| 3        | a                 | x y           |
| 4        | b c               | z             |

The old description is `a b c`. Every exchange has total width three. Forward
selection prefers the shorter incoming Collection. Locations 1 and 4 offer one
Mass each. Location 1 wins on the earlier description offset. It occupies `a b`,
blocking 3 and 4. Location 2 takes `c`. The new description is `x y z`, composed
of `x` and `y z`.

On return, locations 2 and 3 offer one Mass each. Location 3 wins on the earlier
description offset. It occupies `x y`, blocking 1 and 2. Location 4 takes `z`.
This recovers `a b c` as `a` and `b c`. Even the division of the description
into changed Collections has shifted. The example shows what this rule permits.
The [observed counts](returns.md) measure whether it happened in the English
data.

## Whole blank decisions

Call the stricter vote `coordinates`. Keep the changed description in outcome 1
and the original in outcomes 2 and 3. Use the original vote and tie order. Emit
a complete description through End with the existing literal fallback on an
empty source list. Reconstruct the original three votes too. Only after all
decisions, compare their digests against the issued `shared`, `repeated` and
`reciprocal` ledgers. Report how often the stricter check changes a proposal and
a whole blank reply. If replies change, the writer's scorer can compare those
cases against independent reference descriptions. This check concerns the
identity of the exchange. Neither form of restoration establishes equivalence in
Meaning.
