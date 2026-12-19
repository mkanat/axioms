import Mathlib.Algebra.Group.Basic
import Mathlib.Order.Basic
import Mathlib.Tactic.Abel

namespace ReasonSpace

/-- The order on changes derived in Paper.Base.model after removing null changes. -/
structure OrderModel (G R : Type*) [AddCommGroup G] [PartialOrder R] where
  L : G → R
  total : ∀ x y, L x ≤ L y ∨ L y ≤ L x
  least : ∀ x, L 0 ≤ L x
  even : ∀ x, L (-x) = L x
  grow : ∀ {x}, x ≠ 0 → L x < L (x+x)
  twice : ∀ x y, L (x+x) ≤ L (y+y) ↔ L x ≤ L y
  /-- Addition of nonnegative signs (§18), carried to the quotient in §19.
  Participation has already been checked in the proof for the original lists. -/
  add_sign : ∀ {x y u}, L (x-u) ≤ L (x+u) → L (y-u) ≤ L (y+u) →
    L (x+y-u) ≤ L (x+y+u)

end ReasonSpace
