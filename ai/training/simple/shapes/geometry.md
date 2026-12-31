# What follows from changing the origin?

[Similarity from Symbols](../../../symbols.md) suggests changing the symbol at
zero and examining the same positions from there. We can also ask what happens
when the symbol at zero moves to another unit and takes part of the text with
it. Here are the consequences for the two operations learned in the
[boundary experiment](protocol.md). They help distinguish predictions from
properties of the construction itself.

## A position that survives

Use `w` for the last Mass in `A`. In the most frequent reordering with two
visible delimiters the single statement has this form.

```text
A    L       B    R    C
… w  ( born  …    )    is …
```

The reordering writes `A C` as its new first unit. The second begins with one
opening word followed by `was born on` and `B`. The word immediately before the
first `(` has been observed to recur after a different kind of split. In the
[worked example](example.md), `w` is `vexley`.

Assume the first `(` starts `L` and the first `is` in `A C` starts `C`. Let `h`
be the number of positions in `L B R`. The distances to `w` are forced by
counting the intervening positions.

| Measured position of `w`                            |    From Start | From first `(` | From first `is` |
| --------------------------------------------------- | ------------: | -------------: | --------------: |
| Before the reordering, if the first `is` starts `C` | length of `A` |             −1 |        −(h + 1) |
| In the new `A C`, if `(` is gone                    | length of `A` |    unavailable |              −1 |

Every position in `A` retains its signed offset from the **first position after
`A`**. That role was filled by `(` and is now filled by `is`. The observation
that different spellings at −1 were repeated is empirical. The fact that
counting back one reaches `w` again is arithmetic. The hypothesis tested on new
inputs is that the repeated word can still be used to open another statement.

## When can both operations apply?

Suppose `C` is `is U who V`. The learned exchange replaces `who` by a period and
`w`. Assume it picks that same occurrence in both orders. The interval strictly
between `(` and `who` has `h + length(U)` positions. Moving `L B R` away leaves
`length(U)` positions between `is` and `who`.

Among eleven training examples with distinct repeated spellings the smallest
distance was 8 intervening positions and the largest was 25. We allowed the full
range in between. The reordering had observed `h` values of 6 and 7. For the new
first unit alone we can ask which distances could have arisen under **some**
observed width.

| Earlier width | Possible number of intervening positions in the new unit |
| ------------: | -------------------------------------------------------: |
|             6 |                                                     2–19 |
|             7 |                                                     1–18 |
|        Either |                                                     1–19 |

The [procedure](compose.py) checks this last interval, the available lengths and
invariant Masses of `A`, the new origin and the positions immediately on either
side of `who`. The second step sees only the new first unit, which omits the
original width. Consequently the tests for the two orders can disagree even on
the distance constraint. One intervening position passes in the new unit. Had
the old width been 6, the old distance would have been only 7.

## When do the results agree?

Let `T` stand for `was born on`. Suppose both orders succeed, the selected
pieces are the same in both, and the new opening is always chosen by copying
`w`. Then the constructions expand literally to

```text
                             A L B R is U who V .
Repeat, then move            A is U . w T B . w V .
Move, then repeat            A is U . w V . w T B .
```

The last two units exchange places. Once the positions agree, this equality
follows without further assumptions about English. The choice of cuts and how
often both paths work remain empirical questions.

The same conclusion need not follow when the second opening for the moved
Collection depends on the current first unit. One ordering consults `A is U`,
the other `A is U who V`. The observed position of a Mass relative to End can
change, and different Masses can be present. Comparing the last two units up to
order then also tests stability of that opening decision.

## What exactly does inversion prove?

A unique inverse can put `B` back between `L` and `R`, restore `who`, and remove
a repeated opening. If the inverse checks that the opening equals the third Mass
from Start instead, a writer using that same fixed position may also recover the
source. The control's choice in the new first unit is especially revealing.

| Length of `A` | Word at position +3 from Start in `A is U` |
| ------------: | ------------------------------------------ |
|             2 | `is`                                       |
|             3 | `w`                                        |
|             4 | The word just before `w`                   |

For a two-word `A` it is possible to insert `is` in place of `w`, undo the
substitution exactly and still have written an incoherent statement. In the
[calibration results](pilot.md) the fixed-position decoder recovered all 119 of
its own three-unit outputs. Only 67 agreed with the decoder expecting the last
word of `A`.

Recovery asks how much of the **input sequence** is recoverable under a chosen
system of positions. Deciding which proposals make natural English, keep the
scope of a statement and preserve its claims requires other evidence. In
particular, a negative Mass in `U` can survive both transformations even as the
new sentence about `V` changes what the passage asserts.
