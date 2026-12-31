# Inferring a second difference

If X aligns with Y in one opening, can we replace **another** word by comparing
where X and Y occurred elsewhere? A [transfer](../exchange/) can use a later Y
directly. Here the donor's next Mass Z differs from both X and Y. The
[plan](plan.md) treats the first alignment as evidence to be tested again. It
follows the
[paper's reciprocal process](../../../../symbols.md#a-recursive-process-for-learning).

| Source                  | Sequence |
| ----------------------- | -------- |
| Current opening         | P X Q    |
| Donor                   | P Y Q Z  |
| Second training article | Y B Z    |
| Third training article  | X B F    |

P and Q are nonempty shared portions of a [one-difference match](../gap/). The
two intervening Collections B are identical to each other. They differ from Q
and have its length. In the original comparison, Y lies two to five positions
before Z. Use only Xs and Ys with 1 to 2,048 training observations each. Count
every eligible occurrence of X once, regardless of how many Y sites support it.
Propose the most frequent F, excluding X, Y and Z, with ties going to the
earliest X site.

The question is whether F improves on **keeping Z** at the first position.
Separately try it against the literal and selected writers. When asking about
six positions change only the first Mass of the donor's reply, then compare with
taking the continuation after F from the other article.

## Controls

The [writing pass](slot.hpp) records alternative votes before reading author
answers. The `pairs` rows with group `both` compare the main ballot with the
indicated alternative wherever both offered a choice.

| Vote                      | Evidence used                                                                          |
| ------------------------- | -------------------------------------------------------------------------------------- |
| `exact`                   | X B F alongside Y B Z on two other articles                                            |
| `every`                   | X B F outside the donor article                                                        |
| `shared`                  | X B F alongside Y B and any real endpoint                                              |
| `distinct`                | X B F alongside Y B and an endpoint other than Z                                       |
| `matched`                 | Earliest `shared` occurrences up to the number in `exact`                              |
| `frequency` and `closest` | Among `shared` candidates take the commonest overall or the nearest to Z's total count |
| `moved`                   | Leave a further position free before Z                                                 |
| `reversed`                | Require Z B Y in place of Y B Z                                                        |
| `allow`                   | Admit F equal to Z                                                                     |
| `other`                   | Try distance three if two before, otherwise two, consistently in both extra articles   |

`new_xqf` requires that X Q F never appeared in training. `new_xq` requires that
even X Q never appeared. `new_distance` checks the simpler relation between X
and F at the original distance. An `exact` witness necessarily supplies such a
relation. The `other` witness can leave it unobserved.

The [endpoint pairing check](pairing.md) counts training articles supporting XF,
YZ, XZ and YF at the required distance, excluding the donor article and the
original Q. The `specific` condition requires at least two articles for each of
XF and YZ, and none for either XZ or YF. The same count can include the
witnesses already used for the earlier vote. It is evidence about the proposed
assignment, without the independence of a fresh article sample.

The [instructions](../reproduce.md) include the two writing stages, outcome
comparisons and [independent verification](check/). An improvement over `every`
is useful evidence about the additional alignment even when both answers do
worse than the original donor.
