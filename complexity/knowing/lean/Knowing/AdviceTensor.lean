import Knowing.AdviceFrame

/-! # Overlaps and the weighted measurement norm -/

noncomputable section
namespace Knowing.MarkedOracle
open Finset
open scoped Classical

namespace Advice

variable {W I : Type} [Fintype W] [Fintype I]

def bounded (A : I → I → ℝ) :=
  (∀ i, ∑ j, (A i j)^2 ≤ 1) ∧ (∀ j, ∑ i, (A i j)^2 ≤ 1)

namespace Frame

variable (a : Frame W I)

def feature (w : W) (z : I × I) := a.b w z.1 * a.b w z.2

def observe (A : I → I → ℝ) (z : I × I) :=
  a.u z.1 * a.u z.2 * A z.1 z.2

def response (A : I → I → ℝ) (w : W) :=
  ∑ i, ∑ j, a.state w i * A i j * a.state w j

theorem overlap (w v : W) :
    dot (a.feature w) (a.feature v) = a.mass w v := by
  unfold mass dot
  rw [Fintype.sum_prod_type,sq]
  simp only [feature,mul_sum,sum_mul]
  exact sum_congr rfl fun _ _ => sum_congr rfl fun _ _ => by ring

theorem factor (A : I → I → ℝ) (w : W) :
    dot (a.feature w) (a.observe A) = a.response A w := by
  unfold dot response
  rw [Fintype.sum_prod_type]
  simp only [feature,b,observe,state]
  exact sum_congr rfl fun _ _ => sum_congr rfl fun _ _ => by ring

theorem cost {A : I → I → ℝ} (h : bounded A) :
    ∑ z, (a.observe A z)^2 ≤ (Fintype.card W : ℝ) := by
  have left : ∑ i, ∑ j, a.u i ^ 4 * (A i j)^2 ≤ (Fintype.card W : ℝ) := by
    rw [←a.trace]
    apply sum_le_sum
    intro i _
    rw [← mul_sum]
    simpa using mul_le_mul_of_nonneg_left (h.1 i) (by positivity : 0 ≤ a.u i ^ 4)
  have right : ∑ i, ∑ j, a.u j ^ 4 * (A i j)^2 ≤ (Fintype.card W : ℝ) := by
    rw [sum_comm,←a.trace]
    apply sum_le_sum
    intro j _
    rw [← mul_sum]
    simpa using mul_le_mul_of_nonneg_left (h.2 j) (by positivity : 0 ≤ a.u j ^ 4)
  rw [Fintype.sum_prod_type]
  have step : 2 * (∑ i, ∑ j, (a.observe A (i,j))^2) ≤
      (∑ i, ∑ j, a.u i ^ 4 * (A i j)^2) + ∑ i, ∑ j, a.u j ^ 4 * (A i j)^2 := by
    rw [mul_sum,←sum_add_distrib]
    apply sum_le_sum
    intro i _
    rw [mul_sum,←sum_add_distrib]
    apply sum_le_sum
    intro j _
    simp only [observe]
    linarith only [sq_nonneg ((a.u i ^ 2 - a.u j ^ 2)*A i j)]
  linarith only [left,right,step]

end Frame
end Advice

end Knowing.MarkedOracle
