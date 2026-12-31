# What can positions tell us?

[Similarity from Symbols](../../../symbols.md) records signed displacements of
one Mass A from another B in the same row. For an occurrence at position `i` and
an origin at `j` the displacement is `i − j`. A given displacement can occur in
one row and a different one in another. Keeping **which row supplied it** lets
us ask whether two relationships held together.

## From a position to a proposed change

Take the [invented village example](plan.md). Number words and punctuation from
zero, with Start just before position zero and End just after the last position.
The old paragraph ends in `of Sora .` and its short row in `in Sora`. The
supplied paragraph ends in `of West Isla .`

| Row                      | Left origin | Occupant and positions | Right origin | Distance between origins |
| ------------------------ | ----------- | ---------------------- | ------------ | -----------------------: |
| Earlier paragraph        | of at 7     | Sora at 8              | period at 9  |                        2 |
| New paragraph            | of at 7     | West at 8, Isla at 9   | period at 10 |                        3 |
| Earlier description      | in at 1     | Sora at 2              | End at 3     |                        2 |
| **Proposed description** | in at 1     | West at 2, Isla at 3   | End at 4     |                        3 |

The first Mass of either occupant has displacement +1 from its left origin. The
last has displacement −1 from its right origin. Both constraints survive the
change of width. Keeping End fixed in the fourth row would violate one of them.
In general, replacing a Collection of width `v` with one of width `w` shifts
every subsequent untouched position by `w − v`. Disjoint replacements add their
shifts. This is why the [inverse](verify/coordinates.md) must use the displaced
short-row positions.

The first three rows are observations. The fourth is a hypothesis. `Sora` was
repeated in two different positions with different origins. Transferring
`West Isla` assumes that this particular correspondence will persist in the new
pair. Aligned intervals elsewhere supply tests of the same hypothesis. The
[examples](examples.md) include a counterexample where a strong positional match
produces `species of member`.

## Why two origin checks can be weaker than one joint check

Suppose the possible descriptions are

- `red kangaroo habitat`
- `rare red bird`
- `small fox`

Can they supply `red fox`? From Start the first row supports `red` at +1. From
End the second row supports `red` at −2. The third row supports `fox` at both +2
and −1 and has the right length. Every position is available from either edge
considered separately. No single occurrence of `red` has both required
displacements.

In [development](results/dev/support.tsv), with the `broad` pool, 38,398
published descriptions passed the two separate checks. Requiring each Mass to
have **one occurrence satisfying both** left 37,572, a difference of 826. Of
those 826 lost opportunities, 330 involved wording absent as a contiguous
interval in every checked source.

Even checking adjacent positions together permits a change of source. The rows
`red fox population` and `arctic fox habitat` together support all three words
of `red fox habitat` at both required distances. They also support each word and
its predecessor together, and the last word and End. The first row supplies the
first two words. The second shares the middle word and supplies the ending.
Neither supplies the complete description. The analogous checks left 36,828
opportunities in development. Requiring the entire row to come from one proposal
left 35,838.

## Where the remaining choice enters

These counts use the correct description in a separate
[diagnostic](support/plan.md). In writing, both the words and the length are
unknown. A vote can select a wrong length or discard a correct answer, even when
all the required positions occur together. In the 35,838 cases with a complete
correct candidate on development, the correct answer lost by votes 6,919 times
and by tie order 1,747 times. See [the writing results](development.md) for what
the procedures actually chose.

When an inferred correspondence becomes a new origin it can reveal positions
that were hidden earlier. It adds no independent observations. Distinguish a
permitted construction, the particular construction selected, and whether that
construction describes the supplied paragraph accurately. Each calls for a
separate check.
