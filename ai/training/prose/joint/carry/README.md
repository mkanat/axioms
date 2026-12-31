# Carrying two positions into a longer continuation

Suppose a writer has already used X twice by aligning one earlier position with
a later return in another article. The
[paper](../../../../symbols.md#multiple-meanings) allows the same Mass to stand
for different Meanings. It may be unnecessary to require every X in sight to
move with each of these two. The [experiment](plan.md) asks how much can be
learned by keeping the two designated positions together while the other
positions stay fixed.

Take every confirmed [whole transfer](../exchange/). Add its proposed words
through the first marked return. Now let the writer ask for **twelve more
positions**, stopping at any earlier paragraph End. Keep all the original
one-difference sites that agree with the proposed words before the return. The
donated Mass Y, at exactly the earlier address whose value X was transferred,
must recur at the designated new position. This ballot always has at least one
site. It can include an incidental occurrence of X or Y at a fixed position.

The first question compares that restriction with leaving the latest Mass free.
The second asks whether evidence from different Ys on different articles leads
to another correct transfer when the writer votes on the six positions following
the insertion.

## Repeated choices of a word

Vote in each column, resolving ties by earliest surviving training site. Keep
only sites that agree with the chosen answer and proceed to the next column.

| Ballot       | Observations used in voting                                                          |
| ------------ | ------------------------------------------------------------------------------------ |
| `designated` | Both selected Xs align to the same Y                                                 |
| `free`       | The second occurrence may be any other ordinary Mass than X                          |
| `unlinked`   | Only the extra sites admitted by `free`                                              |
| `strict`     | The designated sites with no fixed X or Y                                            |
| `incidental` | The other designated sites                                                           |
| `other`      | An X in a different position in the original alignment changes along with the return |
| `exact`      | The original sites with the complete winning marked reply                            |

These votes use ordinary Masses throughout. The `donor` control simply keeps the
words following the initial contributing site. Four other votes can move X
again.

- `donor_replace` changes every later Y at the contributing site to X.
- `after_vote` does this at the earliest final survivor of `designated`.
- `always` marks Y as the address of X **before each vote** in `designated`. A
  literal X stays separate. When the address wins, keep just the sites that
  supplied a mark and write X.
- `supported` repeats this, requiring different Ys at different articles in the
  currently surviving sites that offer a mark. Otherwise vote with all spellings
  intact in that column. The available support can narrow as a continuation
  grows longer.

This conditional test has a different starting point from
[aligning all occurrences again](../repeat/). Here the original length, earlier
position and first marked return remain fixed. The ballots differ in which other
observations can count there.

## Reading the files

`coverage` counts all assignments before checking the remaining article length.
`available` includes the case where the answer just after the insertion is End.
`prior_right` in that table checks the inserted words only. A missing aligned
site means that control does not enter the pair.

`pairs` compares agreement at one, six or twelve positions. Only the
one-position test includes immediate End among those three. `rest` checks the
one to five unconsumed positions of the initial six if any remain. `through_end`
accepts an exact early End as well as twelve exact real words.

`events` takes just the first additional mark for each method on each available
starting point with a mark. `real` counts cases where the author still has an
ordinary Mass at that position. Columns `x` and `y` give the number of matches
with X and with the earliest final survivor's Y. The three neighbor columns
require all three real author positions. `prior_right` here requires agreement
throughout the generated words preceding **that mark** and an ordinary author
position at the mark. `within` and `beyond` refer to the original six positions.

An observed difference between two possible roles is evidence about placement.
The measurements do not identify what the writer meant. See the
[reproduction steps](../reproduce.md),
[hand-constructed controls](synthetic.cpp) and [independent check](check/).
