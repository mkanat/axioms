import Knowing.InternalCapacity

/-! # Counting small subsets at a scale set by the size of the sample -/

noncomputable section
namespace Knowing.Capacity
open Finset
open scoped Classical

variable {I : Type} [Fintype I] {a b : ℕ}

theorem soft_growth (h : 0 < a) : (1+1/(4*(a:ℝ)))^a ≤ 4/3 := by
  let p : ℝ := 1/(4*(a:ℝ))
  have pos : (1:ℝ) ≤ a := by exact_mod_cast h
  have small : p ≤ 1/4 := by
    unfold p
    gcongr
    linarith
  have high : (3/4:ℝ) ≤ (1 + -p)^a := by
    apply le_trans _ (one_add_mul_le_pow (a:= -p) (by linarith) a)
    unfold p
    field_simp
    linarith
  have bound : (1+p)^a * (3/4) ≤ 1 := by
    have np : 0 ≤ p := by unfold p; positivity
    calc
      _ ≤ (1+p)^a * (1 + -p)^a := by gcongr
      _ = ((1+p)*(1 + -p))^a := (mul_pow ..).symm
      _ ≤ 1 := pow_le_one₀ (mul_nonneg (by positivity) (by linarith)) (by nlinarith)
  unfold p at bound
  linarith

theorem radix (ha : 0 < a) : 4*a ≤ 2^(2*a) := by
  rw [pow_mul]
  induction a,ha using Nat.le_induction with
  | base => decide
  | succ i _ h =>
    rw [pow_succ]
    omega

def light (I : Type) [Fintype I] (a b : ℕ) :=
  (univ : Finset (Finset I)).filter fun S => 4*a*S.card ≤ b

theorem tiny (h : 0 < a) (size : Fintype.card I ≤ a*b) : (light I a b).card ≤ 2^b := by
  let p := 1/(4*(a:ℝ))
  have pos : 0 < p := by unfold p; positivity
  let U := light I a b
  have full : (∑ S ∈ U, p^S.card) ≤ (4/3:ℝ)^b := by
    calc
      _ ≤ ∑ S ∈ (univ : Finset I).powerset, p^S.card :=
        sum_le_sum_of_subset_of_nonneg (fun S _ => mem_powerset.mpr (subset_univ _))
          (fun _ _ _ => by positivity)
      _ = ∏ _ : I, (1+p) := by rw [prod_one_add]; simp
      _ ≤ ((1+p)^a)^b := by
        rw [prod_const,card_univ,← pow_mul]
        exact pow_le_pow_right₀ (by linarith) size
      _ ≤ _ := pow_le_pow_left₀ (by positivity) (soft_growth h) _
  have lower : (U.card : ℝ) ≤ ((4:ℝ)*a)^(b/(4*a)) * ∑ S ∈ U, p^S.card := by
    rw [mul_sum]
    calc
      _ = ∑ _S ∈ U, (1:ℝ) := by simp
      _ ≤ _ := by
        apply sum_le_sum
        intro S hs
        have bound : S.card ≤ b/(4*a) :=
          (Nat.le_div_iff_mul_le (by positivity)).mpr ((mul_comm ..).trans_le (mem_filter.mp hs).2)
        have ge : (1:ℝ) ≤ 4*a := by exact_mod_cast (by omega : 1 ≤ 4*a)
        have eq : (4*(a:ℝ))^S.card * p^S.card = 1 := by
          rw [← mul_pow]
          unfold p
          field_simp
          exact one_pow _
        exact eq.ge.trans (mul_le_mul_of_nonneg_right (pow_le_pow_right₀ ge bound) (by positivity))
  have top : (((4:ℝ)*a)^(b/(4*a)))^2 ≤ 2^b := by
    have cap : (4:ℝ)*a ≤ 2^(2*a) := by exact_mod_cast radix h
    have le := Nat.mul_div_le b (4*a)
    rw [← pow_mul]
    apply (pow_le_pow_left₀ (by positivity) cap _).trans
    rw [← pow_mul]
    exact pow_le_pow_right₀ (by norm_num) ((show 2*a*(b/(4*a)*2) = 4*a*(b/(4*a)) by ring).trans_le le)
  have square : ((U.card:ℝ))^2 ≤ ((2:ℝ)^b)^2 := by
    apply (pow_le_pow_left₀ (by positivity) (lower.trans
      (mul_le_mul_of_nonneg_left full (by positivity))) 2).trans
    rw [mul_pow]
    conv_rhs => rw [sq]
    refine mul_le_mul top ?_ (sq_nonneg _) (by positivity)
    rw [← pow_mul,mul_comm,pow_mul]
    exact pow_le_pow_left₀ (by positivity) (by norm_num) _
  exact_mod_cast le_of_sq_le_sq square (by positivity)

end Knowing.Capacity
