import Mathlib.Analysis.InnerProductSpace.Convex
import Mathlib.Tactic.Module

namespace ReasonSpace

/-- The order on changes derived in Paper.Base.model after removing null changes. -/
structure OrderModel (G R : Type*) [AddCommGroup G] [PartialOrder R] where
  L : G → R
  total : ∀ x y, L x ≤ L y ∨ L y ≤ L x
  least : ∀ x, L 0 ≤ L x
  even : ∀ x, L (-x) = L x
  grow : ∀ {x}, x ≠ 0 → L x < L (x+x)
  twice : ∀ x y, L (x+x) ≤ L (y+y) ↔ L x ≤ L y
  agree : ∀ {x y u}, u ≠ 0 → x ≠ u → x ≠ -u → y ≠ u → y ≠ -u →
    x+y ≠ u+u → x+y ≠ -(u+u) →
    L (x-u) ≤ L (x+u) → L (y-u) ≤ L (y+u) →
    L (x+y-(u+u)) ≤ L (x+y+(u+u)) ∧
    (L (x-u) < L (x+u) → L (x+y-(u+u)) < L (x+y+(u+u)))

end ReasonSpace
