import Knowing.ProfileMass

/-! # The loss from ordering profile ties, one vertex at a time -/

noncomputable section
namespace Knowing.GraphCode
open Finset
open scoped Classical

variable {α : Type} [Fintype α] {n : ℕ} {w : α → ℝ}

variable {z : ℝ}

theorem repeated (bound : ∀ x, w x ≤ z) (a : Sym α n) :
    (∑ x, frequency x a * w x) ≤ (n:ℝ)*z := by
  rw [← total_frequency a,sum_mul]
  exact sum_le_sum fun x _ => mul_le_mul_of_nonneg_left (bound x) (by unfold frequency; positivity)

omit [Fintype α] in
theorem once_pos (pos : ∀ x, 0 ≤ w x) (s : Sym α n) : 0 ≤ once w s := by
  rw [once]
  split
  · exact nonnegative pos _
  exact le_rfl

omit [Fintype α] in
theorem distinct_insert (pos : ∀ x, 0 ≤ w x) (x : α) (a : Sym α n) :
    ((1-frequency x a)*w x)*once w a ≤ (frequency x a+1)*once w (Sym.cons x a) := by
  by_cases h : x ∈ (a : Multiset α)
  · have freq : (1:ℝ) ≤ frequency x a := by
      have one : 1 ≤ Multiset.count x (a : Multiset α) := Multiset.count_pos.mpr h
      unfold frequency
      exact_mod_cast one
    exact le_trans (mul_nonpos_of_nonpos_of_nonneg
      (mul_nonpos_of_nonpos_of_nonneg (sub_nonpos.mpr freq) (pos x)) (once_pos pos _))
      (mul_nonneg (by linarith) (once_pos pos _))
  have zero : frequency x a = 0 := by simp [frequency,Multiset.count_eq_zero.mpr h]
  by_cases no : (a : Multiset α).Nodup <;>
    simp [zero,once,Sym.coe_cons,Multiset.nodup_cons,h,no,mass_insert]

theorem weak_step (pos : ∀ x, 0 ≤ w x) (total : ∑ x, w x = 1)
    (bound : ∀ x, w x ≤ z) (n : ℕ) :
    ((n:ℝ)+1) * (∑ s ∈ rows α (n+1), mass w s) ≤
      (1+(n:ℝ)*z) * (∑ s ∈ rows α n, mass w s) := by
  rw [by_row (fun {_} s => mass w s),mul_sum]
  apply sum_le_sum
  intro a _
  simp_rw [mass_insert,← mul_assoc]
  rw [← sum_mul]
  apply mul_le_mul_of_nonneg_right _ (nonnegative pos _)
  simp_rw [add_mul,one_mul]
  rw [sum_add_distrib,total,add_comm]
  exact add_le_add_right (repeated bound a) _

theorem strict_step (pos : ∀ x, 0 ≤ w x) (total : ∑ x, w x = 1)
    (bound : ∀ x, w x ≤ z) (n : ℕ) :
    (1-(n:ℝ)*z) * (∑ s ∈ rows α n, once w s) ≤
      ((n:ℝ)+1) * (∑ s ∈ rows α (n+1), once w s) := by
  rw [by_row (fun {_} s => once w s),mul_sum]
  apply sum_le_sum
  intro a _
  refine le_trans ?_ (sum_le_sum fun x _ => distinct_insert pos x a)
  rw [← sum_mul]
  apply mul_le_mul_of_nonneg_right _ (once_pos pos _)
  simp_rw [sub_mul,one_mul]
  rw [sum_sub_distrib,total]
  exact sub_le_sub_left (repeated bound a) _

end Knowing.GraphCode
