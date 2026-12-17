import Knowing.AdviceAgreement

/-! # Measurement weights of an ensemble of pure advice states -/

noncomputable section
namespace Knowing.MarkedOracle
open Finset
open scoped Classical

namespace Advice

variable {W I : Type} [Fintype W] [Fintype I]

/-- In a basis diagonalizing the sum of the density matrices, set unused
columns to zero. The normalized states have coordinates u i ^ 2 * v w i,
where the columns of v are orthonormal. Complex states may be realified. -/
structure Frame (W I : Type) [Fintype W] [Fintype I] where
  u : I → ℝ
  v : W → I → ℝ
  unit : ∀ w, ∑ i, (u i ^ 2 * v w i)^2 = 1
  ortho : ∀ i j, ∑ w, v w i * v w j = if i = j then (if u i = 0 then 0 else 1) else 0

namespace Frame

variable (a : Frame W I)

def state (w : W) (i : I) := a.u i ^ 2 * a.v w i
def b (w : W) (i : I) := a.u i * a.v w i

/-- The Gram matrix squared entrywise gives the transition probabilities
of the pretty good measurement with a uniform prior. -/
def mass (w z : W) := (dot (a.b w) (a.b z))^2

theorem column (i : I) : ∑ w, (a.v w i)^2 = (if a.u i = 0 then 0 else 1) := by
  simpa [sq] using a.ortho i i

theorem trace : ∑ i, a.u i ^ 4 = (Fintype.card W : ℝ) := by
  calc
    _ = ∑ i, a.u i ^ 4 * ∑ w, (a.v w i)^2 := by
      apply sum_congr rfl
      intro i _
      rw [a.column]
      split <;> simp_all
    _ = ∑ w, ∑ i, (a.u i ^ 2 * a.v w i)^2 := by
      simp only [mul_sum]
      rw [sum_comm]
      apply sum_congr rfl
      intro w _
      exact sum_congr rfl fun i _ => by ring
    _ = _ := by simp [a.unit]

theorem gram (w z : W) : dot (a.b w) (a.b z) = dot (a.state w) (a.v z) := by
  unfold dot
  apply sum_congr rfl
  intro i _
  unfold b state
  ring

theorem isometry (y : I → ℝ) (zero : ∀ i, a.u i = 0 → y i = 0) : ∑ z, (dot y (a.v z))^2 = ∑ i, (y i)^2 := by
  calc
    _ = ∑ i, ∑ j, ∑ z, y i * a.v z i * (y j * a.v z j) := by
      simp only [dot,sq,sum_mul,mul_sum]
      rw [sum_comm]
      apply sum_congr rfl
      intro i _
      rw [sum_comm]
      exact sum_congr rfl fun _ _ => sum_congr rfl fun _ _ => mul_comm _ _
    _ = ∑ i, ∑ j, (y i * y j) * ∑ z, a.v z i * a.v z j := by
      simp only [mul_sum]
      exact sum_congr rfl fun _ _ => sum_congr rfl fun _ _ =>
        sum_congr rfl fun _ _ => by ring
    _ = _ := by
      apply sum_congr rfl
      intro i _
      by_cases hi : a.u i = 0
      · simp [zero i hi]
      simp [a.ortho,mul_ite,sq,hi]

theorem row (w : W) : ∑ z, a.mass w z = 1 := by
  simp only [mass,gram]
  exact (a.isometry (a.state w) (by intro i e; simp [state,e])).trans (a.unit w)

theorem diagonal : ∑ w, a.mass w w ≤ (Fintype.card I : ℝ) := by
  calc
    _ ≤ ∑ w, ∑ i, (a.v w i)^2 := by
      apply sum_le_sum
      intro w _
      rw [mass,gram]
      have h : ∑ i, (a.state w i)^2 = 1 := a.unit w
      exact (sum_mul_sq_le_sq_mul_sq ..).trans_eq (by rw [h,one_mul])
    _ ≤ ∑ _i : I, (1:ℝ) := by
      rw [sum_comm]
      apply sum_le_sum
      intro i _
      rw [a.column]
      split <;> norm_num
    _ = _ := by simp

end Frame
end Advice

end Knowing.MarkedOracle
