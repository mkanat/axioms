import ReasonSpace.Representation.Measurement.OrderModel
import Mathlib.Tactic.Module

namespace ReasonSpace.OrderModel
variable {G R : Type*} [AddCommGroup G] [PartialOrder R] (m : OrderModel G R)
variable {x y u : G}

/-- The nonnegative sign in the derived order of §19. -/
def Sign (x u : G) := m.L (x-u) ≤ m.L (x+u)

theorem flip (x u : G) : m.Sign x (-u) ↔ m.L (x+u) ≤ m.L (x-u) := by
  simp only [Sign, neg_neg, sub_eq_add_neg]

theorem sym (x u : G) : m.Sign x u ↔ m.Sign u x := by
  unfold Sign
  rw [← m.even (x-u), neg_sub, add_comm]

theorem center (u : G) : m.Sign 0 u := by simp [Sign,m.even]

theorem prefer (a b : G) : m.Sign (a+b) (b-a) ↔ m.L a ≤ m.L b := by
  unfold Sign
  rw [show a+b-(b-a) = a+a by abel,show a+b+(b-a) = b+b by abel,m.twice]

theorem add (a : m.Sign x u) (b : m.Sign y u) : m.Sign (x+y) u :=
  m.add_sign a b

include m
theorem nonzero (hu : u ≠ 0) : u+u ≠ 0 := by
  intro e
  have h := m.grow hu
  rw [e] at h
  exact h.not_ge (m.least _)

end ReasonSpace.OrderModel
