import Knowing.ProbeTree

/-! # Counting tables on which one guess has a given advantage -/

noncomputable section
namespace Knowing.Layers
open Finset Real
open scoped Classical

def signed (b y : Bool) : ℝ := if b = y then 1 else -1

variable {A : Type} [Fintype A] {ε : ℝ}

def near (ε : ℝ) (g : A → Bool) :=
  univ.filter fun h : A → Bool => 2*ε*Fintype.card A ≤ ∑ i, signed (g i) (h i)

theorem near_iff (g h : A → Bool) :
    h ∈ near ε g ↔ (1/2+ε)*(Fintype.card A:ℝ) ≤
      ((univ.filter fun i => g i = h i).card:ℝ) := by
  have each (i) : signed (g i) (h i) = (if g i = h i then 2 else 0 : ℝ) - 1 := by
    unfold signed
    split <;> norm_num
  simp only [near,mem_filter,mem_univ,true_and,each,sum_sub_distrib,← sum_filter,
    sum_const,nsmul_eq_mul,card_univ]
  constructor <;> intro h <;> linarith

theorem tilt_bound (x : ℝ) (hx : -1/2 ≤ x) :
    exp (x-2*x^2) ≤ 1+x := by
  have eq := add_one_le_exp (-(x-2*x^2))
  rw [exp_neg] at eq
  have h : 1 ≤ (1+x)*(-(x-2*x^2)+1) := by
    nlinarith [mul_nonneg (sq_nonneg x) (show 0 ≤ 1+2*x by linarith)]
  have le := h.trans (mul_le_mul_of_nonneg_left eq (by linarith))
  rw [← div_eq_mul_inv,le_div_iff₀ (exp_pos _),one_mul] at le
  exact le

theorem near_size (a : 0 ≤ ε) (b : ε ≤ 1) (g : A → Bool) :
    ((near ε g).card:ℝ) ≤ Fintype.card (A → Bool) * exp (-(ε^2*Fintype.card A/2)) := by
  let tilt := fun (i : A) (v : Bool) => 1 + ε/2 * signed (g i) v
  let weight := fun h : A → Bool => ∏ i, tilt i (h i)
  have pos (i v) : 0 ≤ tilt i v := by
    unfold tilt signed
    split <;> linarith
  have total : ∑ h, weight h = (Fintype.card (A → Bool):ℝ) := by
    have step (i : A) : ∑ v : Bool, tilt i v = 2 := by
      simp only [tilt,signed,Fintype.sum_bool]
      cases g i <;> norm_num <;> ring
    unfold weight
    rw [← Fintype.prod_sum tilt]
    simp only [step]
    simp
  let t := ε^2 * Fintype.card A / 2
  have hit (h) (mem : h ∈ near ε g) : exp t ≤ weight h := by
    have adv := (mem_filter.mp mem).2
    have one (i) : exp (ε/2 * signed (g i) (h i) - ε^2/2) ≤ tilt i (h i) := by
      have low : -1/2 ≤ ε/2*signed (g i) (h i) := by unfold signed; split <;> linarith
      have u := tilt_bound _ low
      rw [show 2*(ε/2*signed (g i) (h i))^2 = ε^2/2 by unfold signed; split <;> ring] at u
      exact u
    refine le_trans ?_ (prod_le_prod₀ (fun i _ => (exp_pos _).le) (fun i _ => one i))
    rw [← exp_sum,exp_le_exp,sum_sub_distrib,← mul_sum,sum_const,nsmul_eq_mul,card_univ]
    unfold t
    nlinarith [mul_le_mul_of_nonneg_left adv a]
  have h : ((near ε g).card:ℝ) * exp t ≤ Fintype.card (A → Bool) := by
    rw [← total,← nsmul_eq_mul,← sum_const]
    exact (sum_le_sum hit).trans (sum_le_sum_of_subset_of_nonneg (subset_univ _)
      (fun _ _ _ => prod_nonneg fun _ _ => pos _ _))
  rw [exp_neg,← div_eq_mul_inv,le_div_iff₀ (exp_pos _)]
  exact h

end Knowing.Layers
