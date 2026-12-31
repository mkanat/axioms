# When does a column stay put?

In the paper's [alignment by Mass](../../../symbols.md#alignment-by-mass), `the`
stays in the same column despite considerable variation in the previous column.
An observation of that kind suggests a useful test for an uncertain
continuation. If the earlier Collection stays the same, and different Masses
stand in the position of the last visible word, do we still see the same Mass
immediately afterward?

This is a **development choice**. The [initial plan](plan.md) tested the number
of different spellings and articles among the supporters of a proposal. The
first development results led us to try using this information to decide whether
to write. We compared at least two or three spellings, requiring either a strict
majority or unanimity, and tried several orders for using that evidence. All
results used in the choice come from development. The test is a separate check.

## The selected procedure

Use only the [main openings](plan.md#openings), ending in `P x`. The last two
visible Masses have never appeared consecutively in training. Find all earlier
occurrences of `P y f …`. Each real `y` can supply one first vote for `f`. End
can be proposed.

Ask for the same first position from at least two **different spellings** of
`y`, backed by at least two **different articles**. Also require that it occur
in **more than half** of the voting rows. Each occurrence votes once, even if an
article has several occurrences. Try these sets in order.

1. **All occurrences** with a real `y`. These can include punctuation and
   spellings too rare for the partner pool. They give no special credit for a
   match with `x`.
2. **Two-sided partners** of `x`, learned from observations outside the article
   half supplying each donor. Require a common signed column on each side of `x`
   and `y` on a single pair of observations. This is
   [the across condition](ballots.md).
3. **Familiar placements** from [the common pool](ballots.md) of donors with
   enough observations of both spellings. Require an actual occurrence of `x f`
   somewhere in training. Each qualifying donor still votes once.

At the first successful stage, finish by column among its surviving rows. If
that stage agrees with the literal first choice, retain the entire original
literal continuation. If all three stages fail, also keep the literal. This
means a weaker stage cannot overturn a stronger stage agreeing with the literal
choice.

The [writer](agreement.py) saves two compact ledgers.

- `.agreement` contains all resulting changes to the one-occurrence literal vote
  by column.
- `.unseen` takes only changes whose first position `f` was **never** observed
  after `x` anywhere in training. The selection happens **after voting**,
  keeping all familiar competitors in both of the first two stages. In
  [the original experiment](reproduce.md), `.novel` restricts the options to new
  pairs **before** voting.

Every six-position continuation here is an observed continuation of some donor.
Its placement after `x` can be new. See [construction](construction.md) for a
test where the six positions themselves can be new.

## Controlled comparisons

[Scoring](agreement_score.py) checks both compact ledgers and restores all
unchanged replies. For a comparison of the second stage, both sides retain the
same first and third stages. A cut where only the control can obtain a majority
still counts. The names in the results tables have these meanings.

| Variant                                                      | Change                                                                                                                                |
| ------------------------------------------------------------ | ------------------------------------------------------------------------------------------------------------------------------------- |
| `omit`                                                       | Remove stage two. Use all donors and then familiar placements.                                                                        |
| `no_first`, `no_last`                                        | Omit the corresponding stage.                                                                                                         |
| `pool`, `split`, `mirror`, `first_k`, `amount_k`, and others | Use that [ballot](ballots.md) in place of stage two.                                                                                  |
| `across_first`                                               | Reverse the order of the first two stages.                                                                                            |
| `only_any`, `only_pool`, `only_across`, `only_known`         | Require a majority with diverse support using this single set.                                                                        |
| `fixed`, `across_fixed`                                      | Require unanimity in the selected stages or just the two-sided ballot.                                                                |
| `pair_last`                                                  | Replace the final stage by the product vote on familiar placements, requiring the same diversity and dropping the majority condition. |
| `any`, `product`, `replies`                                  | Use just the original ballot with the literal fallback, requiring no additional diversity or majority.                                |

The amount control `amount_k` takes as many eligible observations in each half
as the two-sided match admitted. It chooses the `y` spellings with the closest
total training count to `x`, comparing the ratio of the smaller to larger count.
It still uses how **many** alignments were possible at this opening.
[Changing the evidence for x](matched.md) gives a separate control.

The development choice used multiple outcomes. For example, among 105,166
eligible openings, `pair_last` recovered 20,783 first positions compared with
20,670 here. It recovered 9,112 alphabetic first positions compared with 9,465
and 4,152 two-position runs compared with 4,315. The chosen procedure keeps the
same unweighted criterion at all three stages. The size-matched frequency
control recovered 20,694 first positions, 9,454 alphabetic ones, and the same
4,315 two-position runs. This is a reason to test whether the identity of the
observed partners matters separately from how much evidence is required to act.
