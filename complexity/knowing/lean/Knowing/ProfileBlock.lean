import Knowing.ProfileBounds

/-! # Uniform control of all occupied colors using one tie estimate -/

noncomputable section
namespace Knowing.GraphCode
open Finset
open scoped Classical

variable {I : Type} {z : ℝ}

theorem pairs_add (m n : ℕ) : (m+n).choose 2 = m.choose 2 + n.choose 2 + m*n := by
  have one (w : ℕ) : 2*w.choose 2 + w = w^2 := by
    rw [Nat.two_mul_choose_two,Nat.mul_sub,Nat.mul_one,sq]
    exact Nat.sub_add_cancel (by nlinarith)
  linarith only [one m,one n,one (m+n)]

theorem Band.blocks {lo hi : I → ℝ} {sizes : I → ℕ} (hz : 0 ≤ z)
    (row : ∀ i, Band (((sizes i).choose 2:ℝ)*z) (lo i) (hi i))
    (s : Finset I) :
    Band (((∑ i ∈ s, sizes i).choose 2:ℝ)*z) (∏ i ∈ s, lo i) (∏ i ∈ s, hi i) := by
  induction s using Finset.induction_on with
  | empty => simpa using Band.unit
  | @insert i s fresh ih =>
    rw [sum_insert fresh,prod_insert fresh,prod_insert fresh,pairs_add]
    apply ((row i).combine ih).more
    rw [← add_mul,← Nat.cast_add]
    exact mul_le_mul_of_nonneg_right (by exact_mod_cast Nat.le_add_right _ _) hz

theorem joint {A : I → Type} [∀ i, Fintype (A i)] (p : ∀ i, A i → ℝ)
    (pos : ∀ i x, 0 ≤ p i x) (total : ∀ i, ∑ x, p i x = 1)
    (bound : ∀ i x, p i x ≤ z) (hz : 0 ≤ z) (m : I → ℕ) (s : Finset I) :
    Band (((∑ i ∈ s, m i).choose 2:ℝ)*z)
      (∏ i ∈ s, strictMass (p i) (m i)) (∏ i ∈ s, weakMass (p i) (m i)) :=
  Band.blocks (sizes:=m) hz (fun i => factorial_savings (pos i) (total i) (bound i) hz _) s

theorem Band.limits {r l h : ℝ} (p : Band r l h) (small : r < 1) :
    1-r ≤ l ∧ h ≤ 1/(1-r) :=
  ⟨p.lower,(le_div_iff₀ (by linarith : 0 < 1-r)).mpr (by rw [mul_comm]; exact p.upper)⟩

end Knowing.GraphCode
