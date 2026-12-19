import ReasonSpace.Representation.Measurement.OrderModel

namespace ReasonSpace.OrderModel
variable {G R : Type*} [AddCommGroup G] [PartialOrder R] (m : OrderModel G R)
variable {x y u : G}

/-- The nonnegative sign in the derived order of §19. -/
def B (x u : G) := m.L (x-u) ≤ m.L (x+u)

theorem flip (x u : G) : m.B x (-u) ↔ m.L (x+u) ≤ m.L (x-u) := by
  simp only [B, neg_neg, sub_eq_add_neg]

theorem sym (x u : G) : m.B x u ↔ m.B u x := by
  unfold B
  rw [← m.even (x-u), neg_sub, add_comm]

theorem center (u : G) : m.B 0 u := by simp [B,m.even]

theorem prefer (a b : G) : m.B (a+b) (b-a) ↔ m.L a ≤ m.L b := by
  unfold B
  rw [show a+b-(b-a) = a+a by abel,show a+b+(b-a) = b+b by abel,m.twice]

theorem add (a : m.B x u) (b : m.B y u) : m.B (x+y) u :=
  m.add_sign a b

include m
theorem nonzero (hu : u ≠ 0) : u+u ≠ 0 := by
  intro e
  have h := m.grow hu
  rw [e] at h
  exact h.not_ge (m.least _)

end ReasonSpace.OrderModel
