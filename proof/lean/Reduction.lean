import ReasonSpace.Consequences.Decisions.Comparisons
import Mathlib.LinearAlgebra.Matrix.PosDef

/-! Algebraic steps in Sections 8 and 9 of Proof From Reason Alone.
The construction of fresh labels and its size bounds are in the paper. -/

namespace ReasonProof

open scoped RealInnerProductSpace

variable {V : Type*} [NormedAddCommGroup V] [InnerProductSpace ℝ V]

/-- Each step of the closed walk is enforced by two midpoint tests. -/
theorem walk_step (R S H U W : V) (a : H = midpoint ℝ R U)
    (b : H = midpoint ℝ S W) : S - R = U - W := by
  rw [ReasonSpace.extend_iff] at a b
  rw [a, b]
  module

/-- A single individual tie for one choice of signs. -/
def SymmetricTie (base u v : V) : Prop :=
  dist (base + u) (base + v) = dist (base + u) (base - v)

theorem tie_iff (b u v : V) : SymmetricTie b u v ↔ ⟪u,v⟫ = 0 := by
  unfold SymmetricTie
  rw [eq_comm, ReasonSpace.neutral, add_sub_cancel_left]

theorem four_ties {a b c d u v r s : V}
    (pp : SymmetricTie a (u + r) (v + s)) (pm : SymmetricTie b (u + r) (v - s))
    (mp : SymmetricTie c (u - r) (v + s)) (mm : SymmetricTie d (u - r) (v - s)) :
    ⟪u,v⟫ = 0 := by
  simp only [tie_iff, inner_add_left, inner_add_right, inner_sub_left, inner_sub_right]
    at pp pm mp mm
  linarith

/-- The four ties are achievable with orthogonal auxiliary directions. -/
theorem make_ties (a b c d u v r s : V)
    (uv : ⟪u,v⟫ = 0) (us : ⟪u,s⟫ = 0) (rv : ⟪r,v⟫ = 0) (rs : ⟪r,s⟫ = 0) :
    SymmetricTie a (u + r) (v + s) ∧ SymmetricTie b (u + r) (v - s) ∧
    SymmetricTie c (u - r) (v + s) ∧ SymmetricTie d (u - r) (v - s) := by
  simp [tie_iff, inner_add_left, inner_add_right, inner_sub_left, inner_sub_right,
    uv, us, rv, rs]

/-- The query on the two frame endpoints reads the sign of a Gram entry. -/
theorem read_entry {x y t e : V} (xe : ⟪x,e⟫ = 0) (ty : ⟪t,y⟫ = 0)
    (mix : ⟪x + t, y - e⟫ = 0) (o : V) :
    ⟪t,e⟫ = ⟪x,y⟫ ∧
    dist (o + t) (o - e) ^ 2 - dist (o + t) (o + e) ^ 2 = 4 * ⟪x,y⟫ := by
  rw [inner_add_left, inner_sub_right, inner_sub_right, xe, ty] at mix
  rw [ReasonSpace.opposite, add_sub_cancel_left]
  constructor <;> linarith

section Slack
variable {I W : Type} [AddCommGroup W] [Module ℝ W]
    (A : Matrix I I ℝ →ₗ[ℝ] W) (b : W)

def Branch (z : ℝ) : Prop :=
  ∃ (S : Matrix I I ℝ) (h : ℝ), S.PosSemidef ∧ 0 ≤ h ∧ 0 ≤ z ∧
    A S = h • b ∧ h + z = 1

theorem always_possible : Branch A b 1 :=
  ⟨0, 0, Matrix.PosSemidef.zero, le_rfl, zero_le_one, by simp, by simp⟩

theorem tie_possible : Branch A b 0 ↔ ∃ S, Matrix.PosSemidef S ∧ A S = b := by
  constructor
  · rintro ⟨S, h, ps, _, _, eq, hz⟩
    rw [add_zero] at hz
    exact ⟨S, ps, by simpa [hz] using eq⟩
  · rintro ⟨S, ps, eq⟩
    exact ⟨S, 1, ps, zero_le_one, le_rfl, by simpa using eq, by simp⟩

theorem forced_positive :
    (∀ z, Branch A b z → 0 < z) ↔ ¬ ∃ S, Matrix.PosSemidef S ∧ A S = b := by
  rw [← tie_possible]
  constructor
  · exact fun h zero => (lt_irrefl 0) (h 0 zero)
  · intro noZero z hz
    have nonneg := hz.choose_spec.choose_spec.2.2.1
    exact lt_of_le_of_ne nonneg (fun eq => noZero (eq.symm ▸ hz))

end Slack

theorem growth (a : ℕ → ℝ) (k : ℕ) (start : a 0 = 2)
    (step : ∀ i < k, (a i)^2 ≤ a (i + 1)) : (2 : ℝ)^(2^k) ≤ a k := by
  induction k with
  | zero => simp [start]
  | succ n ih =>
    rw [pow_succ (2 : ℕ) n, pow_mul]
    exact (pow_le_pow_left₀ (by positivity) (ih (fun i l => step i (by omega))) 2).trans
      (step n (by omega))

end ReasonProof
