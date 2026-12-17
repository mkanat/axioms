import Knowing.DetectorChoice

/-! # Independent rare bits with a constant probability of odd parity -/

noncomputable section
namespace Knowing.Encoder
open Finset
open scoped Classical

open Hash Batch SparseParity Pairs

variable {n u : ℕ}

abbrev Column (n u : ℕ) := Fin n → Fin (2*u)

def rareBit (a : Fin (2*u)) := decide (a.val = 0)

def rareColumn (a : Column n u) : Masks n := fun i => rareBit (a i)

theorem rare_count (pu : 0 < u) :
    Advice.count (fun a : Fin (2*u) => rareBit a = true) = 1 := by
  let b : Fin (2*u) := ⟨0,by omega⟩
  have eq (a : Fin (2*u)) : rareBit a = true ↔ a = b := by
    simp [rareBit,Fin.ext_iff,b]
  unfold Advice.count
  simp_rw [eq]
  simp

theorem rare_row (pu : 0 < u) (i : Fin n) :
    2*u*Advice.count (fun c : Column n u => rareColumn c i = true) =
      Fintype.card (Column n u) := by
  have eq := Advice.marginal i (fun a : Fin (2*u) => rareBit a = true)
  rw [rare_count pu,mul_one,Fintype.card_fin] at eq
  exact eq

theorem rare_sign (pu : 0 < u) :
    (∑ a : Fin (2*u), sign (rareBit a)) = ((2*u-2:ℕ):ℤ) := by
  obtain ⟨both,e⟩ := sides (rareBit (u:=u))
  have one : side (rareBit (u:=u)) true = 1 := rare_count pu
  rw [Fintype.card_fin] at both
  omega

theorem sign_product (s : Bits n) (x : Masks n) :
    sign (parity s x) = ∏ i ∈ s, sign (x i) := by
  unfold parity
  induction s using Finset.induction_on with
  | empty => rfl
  | @insert i s no ih =>
    rw [sum_insert no,prod_insert no,← ih]
    cases x i <;> cases (∑ j ∈ s, x j) <;> norm_num [sign,Bool.add_eq_xor]

theorem all_signs (pu : 0 < u) (s : Bits n) :
    (∑ a : Column n u, sign (parity s (rareColumn a))) =
      (((2*u-2)^s.card * (2*u)^(n-s.card) : ℕ):ℤ) := by
  let h := fun (i : Fin n) (a : Fin (2*u)) => if i ∈ s then sign (rareBit a) else (1:ℤ)
  have one (a : Column n u) : sign (parity s (rareColumn a)) = ∏ i, h i (a i) := by
    rw [sign_product]
    exact (Fintype.prod_ite_mem s (fun i => sign (rareBit (a i)))).symm
  have eq (i : Fin n) : (∑ a, h i a) =
      if i ∈ s then ((2*u-2:ℕ):ℤ) else ((2*u:ℕ):ℤ) := by
    by_cases hit : i ∈ s
    · simpa only [h,hit,ite_true] using rare_sign pu
    simp [h,hit]
  simp_rw [one]
  rw [← Fintype.prod_sum h]
  simp_rw [eq]
  rw [← prod_mul_prod_compl s,prod_ite_of_true (fun i hi => hi),
    prod_ite_of_false (fun i hi => mem_compl.mp hi),prod_const,prod_const,card_compl,
    Fintype.card_fin]
  simp only [Nat.cast_mul,Nat.cast_pow]

theorem rare_hit (pu : 0 < u) (s : Bits n) (big : u ≤ s.card) :
    Fintype.card (Column n u) ≤
      4*Advice.count (fun a : Column n u => parity s (rareColumn a) = true) := by
  have a : 2 * (2*u-2)^s.card ≤ (2*u)^s.card := by
    have t := avoid_bound (K:=s.card) (a:=2*u-2) (b:=2) (by omega) (by omega) 1
    rw [Nat.sub_add_cancel (by omega),mul_one,pow_one] at t
    exact t
  have sz : s.card ≤ n := by simpa using card_le_univ s
  have b := Nat.mul_le_mul_right ((2*u)^(n-s.card)) a
  rw [mul_assoc,← pow_add,Nat.add_sub_of_le sz] at b
  have c : Fintype.card (Column n u) = (2*u)^n := by simp [Column]
  let f := fun a : Column n u => parity s (rareColumn a)
  obtain ⟨both,e⟩ := sides f
  have eq : (∑ a, sign (f a)) = _ := all_signs pu s
  change Fintype.card (Column n u) ≤ 4*side f true
  omega

end Knowing.Encoder
