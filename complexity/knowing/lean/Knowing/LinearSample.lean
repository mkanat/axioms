import Knowing.FeasibleBias

/-! # Reducing a balanced family to a linear number of sample points -/

noncomputable section
namespace Knowing.SparseParity
open Finset
open scoped Classical

open Batch Hash Pairs
open Feedback (BiasedAtMost)

variable {I U : Type} [Fintype I] {m : ℕ}

def weight (p : Prop) := if p then 16 else 8

theorem weight_bound (p : I → Prop) (rare : 8*Advice.count p ≤ 5*Fintype.card I) :
    ∑ i, weight (p i) ≤ 13 * Fintype.card I := by
  have one (i : I) : weight (p i) = 8 + 8 * (if p i then 1 else 0) := by
    by_cases h : p i <;> simp [weight,h]
  simp_rw [one]
  rw [sum_add_distrib,sum_const,smul_eq_mul,card_univ,← mul_sum]
  unfold Advice.count at rare
  omega

theorem product_eq (p : I → Prop) :
    ∏ i, weight (p i) = 8^Fintype.card I * 2^Advice.count p := by
  have eq (i : I) : weight (p i) = 8 * 2^(if p i then 1 else 0) := by
    by_cases h : p i <;> simp [weight,h]
  simp_rw [eq]
  rw [prod_mul_distrib,prod_const,card_univ,prod_pow_eq_pow_sum]
  rfl

theorem budget_sample (m : ℕ) (h : 0 < m) :
    2^m * 13^(32*m) < 8^(32*m)*2^(24*m) := by
  rw [pow_mul,pow_mul,pow_mul,← mul_pow,← mul_pow]
  exact Nat.pow_lt_pow_left (by decide) h.ne'

theorem sample_few [Nonempty I] (A : Finset U) (p : U → I → Prop)
    (small : A.card ≤ 2^m) (pos : 0 < m)
    (rare : ∀ u ∈ A, 8*Advice.count (p u) ≤ 5*Fintype.card I) :
    ∃ f : Fin (32*m) → I, ∀ u ∈ A, Advice.count (fun j => p u (f j)) < 24*m := by
  let t := 32*m
  let W := fun (u : U) (f : Fin t → I) => ∏ i, weight (p u (f i))
  let C := Fintype.card (Fin t → I)
  have step (u) (hu : u ∈ A) : (∑ f, W u f) ≤ 13^t*C := by
    have eq := (Fintype.prod_sum (fun _ : Fin t => fun x : I => weight (p u x))).symm
    refine eq.trans_le ?_
    rw [prod_const,card_univ,Fintype.card_fin,show C = (Fintype.card I)^t by simp [C],← mul_pow]
    exact Nat.pow_le_pow_left (weight_bound (p u) (rare u hu)) _
  have upper : (∑ f, ∑ u ∈ A, W u f) < (8^t*2^(24*m))*C := by
    rw [sum_comm]
    refine (sum_le_sum step).trans_lt ?_
    rw [sum_const,smul_eq_mul,← mul_assoc]
    exact Nat.mul_lt_mul_of_pos_right ((Nat.mul_le_mul_right _ small).trans_lt
      (budget_sample _ pos)) Fintype.card_pos
  by_contra! none
  have each (f : Fin t → I) : 8^t*2^(24*m) ≤ ∑ u ∈ A, W u f := by
    obtain ⟨u,hu,le⟩ := none f
    refine le_trans ?_ (single_le_sum (f:=fun x => W x f) (fun _ _ => Nat.zero_le _) hu)
    unfold W
    rw [product_eq (fun i => p u (f i)),Fintype.card_fin]
    exact Nat.mul_le_mul_left _ (Nat.pow_le_pow_right (by decide) le)
  have total := sum_le_sum (s:=univ) (fun f _ => each f)
  rw [sum_const,smul_eq_mul,card_univ,mul_comm] at total
  exact upper.not_ge total

end Knowing.SparseParity
