# How much comes from one word?

A follow-up after **development scores** and before any test access. The
[original plan](plan.md) stays fixed. Among the 34 development Reverse wins for
single over near, 31 had initials beginning with `O` and a name starting with an
`O` word followed by `of`. Just 53 of the 1,062 queries start with that letter.
This suggested a much simpler control. Even excluding the same initials from
training could leave a common positional pattern intact.

The parent will supply `of`, preferring a mask with the fewest contributions
from the exact token `of`, taking the nearest in ties. Compare single against
this choice on all full-training checks and subsets, otherS against this choice
on Reverse, and both 01 and otherS01 against this choice on the checks using
witness portions 2 and 3.

Also split the training-sourced Reverse, Start and Agree checks and the checks
using portions 2 and 3 by the **observed** first letter of the short spelling.
Within `O`, separate cases with at least one possible start at the literal token
`of` from those without. This tests the concentration of a difference without
conditioning on the winning answer or the independent label. Repeat the
comparisons with near, the new `of` control, and the applicable learned omission
control in these groups. For 01 use keep01. For otherS and otherS01 report
comparisons against near and `of` only. Report paired counts using the same
rules as the primary check.

These choices follow inspection of development. They are descriptive checks on
how broadly the positional result applies. A gain confined to `O` would narrow
the transfer claim, even if the independent checks repeat it.
