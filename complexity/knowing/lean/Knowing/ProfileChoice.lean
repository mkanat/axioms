import Knowing.ProfileBlock

/-! # Actual binomial neighborhood profiles -/

noncomputable section
namespace Knowing.GraphCode
open Finset
open scoped Classical

theorem binom_half (m a : ℕ) (pos : 0 < m) : 2*m.choose a ≤ 2^m := by
  cases m with
  | zero => omega
  | succ n =>
    rw [pow_succ,mul_comm 2]
    apply Nat.mul_le_mul_right
    cases a with
    | zero => simpa using (show 1 ≤ 2^n by exact Nat.one_le_pow _ _ (by decide))
    | succ j =>
      rw [Nat.choose_succ_succ]
      by_cases h : j+1 ≤ n
      · have sub : ({j,j+1} : Finset ℕ) ⊆ range (n+1) := by
          simp [Finset.insert_subset_iff]
          omega
        have add := Finset.sum_le_sum_of_subset sub (f:=n.choose)
        rwa [Nat.sum_range_choose,sum_pair (by omega)] at add
      rw [Nat.choose_eq_zero_of_lt (by omega : n < j+1),add_zero]
      exact Nat.choose_le_two_pow _ _

variable {I : Type} [Fintype I]

abbrev Profile (m : I → ℕ) := ∀ i, Fin (m i+1)

def weight (m : I → ℕ) (p : Profile m) : ℝ :=
  ∏ i, ((m i).choose (p i).val : ℝ) / 2^(m i)

theorem weight_nonneg (m : I → ℕ) (p : Profile m) : 0 ≤ weight m p := by
  unfold weight
  positivity

theorem weight_sum (m : I → ℕ) : ∑ p, weight m p = 1 := by
  let f := fun i (j : Fin (m i+1)) => ((m i).choose j.val : ℝ)/2^(m i)
  change (∑ p : Profile m, ∏ i, f i (p i)) = 1
  rw [← Fintype.prod_sum f]
  apply prod_eq_one
  intro i _
  simp only [f,div_eq_mul_inv,← sum_mul]
  rw [Fin.sum_univ_eq_sum_range (fun j => ((m i).choose j:ℝ))]
  rw [← Nat.cast_sum,Nat.sum_range_choose]
  simp

theorem weight_max (m : I → ℕ) (full : ∀ i, 0 < m i) (p : Profile m) :
    weight m p ≤ (1/2:ℝ)^(Fintype.card I) := by
  rw [← Finset.card_univ,← prod_const]
  unfold weight
  refine Finset.prod_le_prod₀ (fun _ _ => by positivity) ?_
  intro i _
  rw [div_le_div_iff₀ (by positivity) (by norm_num),one_mul,mul_comm]
  exact_mod_cast binom_half (m i) (p i).val (full i)

theorem profiles {C : Type} (s : Finset C) {J : C → Type} [∀ c, Fintype (J c)]
    (m : C → ℕ) (sizes : ∀ c, J c → ℕ) (d : ℕ)
    (many : ∀ c, d ≤ Fintype.card (J c)) (full : ∀ c j, 0 < sizes c j) :
    Band (((∑ c ∈ s, m c).choose 2:ℝ)*(1/2:ℝ)^d)
      (∏ c ∈ s, strictMass (weight (sizes c)) (m c))
      (∏ c ∈ s, weakMass (weight (sizes c)) (m c)) :=
  joint _ (fun _ => weight_nonneg _) (fun _ => weight_sum _)
    (fun c x => (weight_max _ (full c) x).trans
      (pow_le_pow_of_le_one (by norm_num) (by norm_num) (many c))) (by positivity) m s

end Knowing.GraphCode
