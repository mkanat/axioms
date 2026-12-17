import Knowing.CorrectedSweep
import Knowing.AdviceList

/-! # Query mass of disjoint addresses chosen from a common advice register -/

noncomputable section
namespace Knowing.MarkedOracle
open Finset
open scoped Classical

namespace Look
open SparseQueries Hybrid

variable {J W I : Type} [Fintype J] [Fintype W] [Fintype I]

/-- Changing the hidden word only changes disjoint sets of addresses. -/
def separate (x : W → J → Bool) (f : J → Bool) :=
  ∀ j w z, x w j ≠ f j → x z j ≠ f j → w = z

/-- The advice is arbitrary. With the target row blank, the map from
the register to the incoming state is fixed for every possible word. -/
def common (a : W → I → ℝ) (v : W → J → ℝ) :=
  ∃ B : I → J → ℝ, (∀ i, ∑ j, (B i j)^2 = 1) ∧ ∀ w j, v w j = ∑ i, a w i * B i j

theorem paid {x : W → J → Bool} {f : J → Bool} {a : W → I → ℝ} {v : W → J → ℝ}
    (unit : ∀ w, ∑ i, (a w i)^2 = 1) (sep : separate x f) (c : common a v) :
    ∑ w, missed (x w) f (v w) ≤ (Fintype.card I : ℝ) := by
  obtain ⟨B,hB,e⟩ := c
  unfold missed
  rw [sum_comm]
  have cell (j : J) : (∑ w, if x w j = f j then 0 else (v w j)^2) ≤ ∑ i, (B i j)^2 := by
    by_cases h : ∃ w, x w j ≠ f j
    · obtain ⟨w,hw⟩ := h
      rw [sum_eq_single w,ite_eq_right hw,e]
      · exact (sum_mul_sq_le_sq_mul_sq ..).trans_eq (by rw [unit,one_mul])
      · intro b _ ne
        exact ite_eq_left (Classical.byContradiction fun bad => ne (sep j b w bad hw))
      · simp
    push Not at h
    simp only [h,↓reduceIte,sum_const_zero]
    exact sum_nonneg fun _ _ => sq_nonneg _
  exact (sum_le_sum (s:=univ) fun j _ => cell j).trans_eq (by rw [sum_comm]; simp [hB])

end Look

end Knowing.MarkedOracle
