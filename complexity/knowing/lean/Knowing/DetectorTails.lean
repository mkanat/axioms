import Knowing.ThinCoin

/-! # Two exact deviation bounds from the same exponential moment -/

noncomputable section
namespace Knowing.Encoder
open Finset
open scoped Classical

open Hash Batch SparseParity
variable {I : Type} [Fintype I] {u v k m t B : ℕ}

theorem moment (P : I → Prop) (hu : 0 < u) (hv : 0 < v)
    (mean : u*(Fintype.card I + Advice.count P) ≤ v*Fintype.card I)
    (slack : B*v^m ≤ u^m * 2^t) :
    B*Advice.count (fun f : Fin m → I => t ≤ Advice.count fun i => P (f i)) ≤
      Fintype.card (Fin m → I) := by
  let w := fun i => 2^(if P i then 1 else 0)
  have a : ∑ i, w i = Fintype.card I + Advice.count P := by
    have eq (i) : w i = 1 + if P i then 1 else 0 := by by_cases h : P i <;> simp [w,h]
    simp_rw [eq]
    rw [sum_add_distrib,sum_const,card_univ,smul_eq_mul,mul_one]
    rfl
  let F := fun f : Fin m → I => t ≤ Advice.count fun i => P (f i)
  let W := fun f : Fin m → I => ∏ i, w (f i)
  have low : 2^t * Advice.count F ≤ ∑ f, W f := by
    rw [Advice.count_card,mul_comm,← smul_eq_mul,← sum_const]
    refine (sum_le_sum (g:=W) (fun f hf => ?_)).trans (sum_le_sum_of_subset (subset_univ _))
    unfold W w
    rw [prod_pow_eq_pow_sum]
    exact Nat.pow_le_pow_right (by decide) (mem_filter.mp hf).2
  have hi : u^m * (∑ f, W f) ≤ v^m * Fintype.card (Fin m → I) := by
    have e : ∑ f, W f = ∏ _i : Fin m, ∑ x, w x :=
      (Fintype.prod_sum (fun _ : Fin m => w)).symm
    rw [e,prod_const,card_univ,Fintype.card_fin,a,Fintype.card_fun,Fintype.card_fin,
      ← mul_pow,← mul_pow]
    exact Nat.pow_le_pow_left mean _
  apply Nat.le_of_mul_le_mul_left _ (pow_pos hu m)
  apply Nat.le_of_mul_le_mul_left _ (pow_pos hv m)
  change v^m * (u^m * (B*Advice.count F)) ≤ _
  calc
    _ = (B*v^m) * (u^m * Advice.count F) := by ring
    _ ≤ (u^m*2^t) * (u^m * Advice.count F) := Nat.mul_le_mul_right _ slack
    _ = u^m*(u^m*(2^t*Advice.count F)) := by ring
    _ ≤ u^m*(v^m*Fintype.card (Fin m → I)) :=
      Nat.mul_le_mul_left _ ((Nat.mul_le_mul_left _ low).trans hi)
    _ = _ := by ring

theorem double_power (hu : 0 < u) : (2*u+1)^u ≤ 2*(2*u)^u := by
  have lo (a j : ℕ) : (a+1)^j * (a+1-j) ≤ a^j*(a+1) := by
    induction j with
    | zero => simp
    | succ j ih =>
      by_cases h : a+1 ≤ j+1
      · rw [Nat.sub_eq_zero_of_le h,mul_zero]; exact Nat.zero_le _
      rw [pow_succ,pow_succ,mul_assoc,mul_assoc,mul_comm a (a+1)]
      refine le_trans (Nat.mul_le_mul_left _ (show (a+1)*(a+1-(j+1)) ≤ (a+1-j)*a from ?_)) ?_
      · exact show (a+1)*(a+1-(j+1)) ≤ (a+1-j)*a by
          have b : a+1-j = (a+1-(j+1))+1 := by omega
          rw [b]
          nlinarith [show a+1-(j+1) ≤ a by omega]
      rw [← mul_assoc,← mul_assoc]
      exact Nat.mul_le_mul_right _ ih
  have hs := lo (2*u) u
  rw [show 2*u+1-u = u+1 by omega] at hs
  apply Nat.le_of_mul_le_mul_right _ (Nat.succ_pos u)
  refine hs.trans ?_
  rw [mul_comm 2 ((2*u)^u),mul_assoc]
  exact Nat.mul_le_mul_left _ (by omega)

theorem many_zeros (P : I → Prop) (rare : 4*Advice.count P ≤ 3*Fintype.card I) (m : ℕ) :
    2^(4*m) * Advice.count (fun f : Fin (64*m) → I =>
      56*m ≤ Advice.count fun i => P (f i)) ≤ Fintype.card (Fin (64*m) → I) := by
  apply moment (u:=4) (v:=7) _ (by decide) (by decide) (by omega)
  rw [pow_mul,pow_mul,pow_mul,pow_mul,← mul_pow,← mul_pow]
  exact Nat.pow_le_pow_left (by decide) _

theorem too_many_hits (P : I → Prop) (pu : 0 < u)
    (mean : 2*u*Advice.count P = Fintype.card I) (k : ℕ) :
    2^k * Advice.count (fun f : Fin (k*u) → I =>
      2*k ≤ Advice.count fun i => P (f i)) ≤ Fintype.card (Fin (k*u) → I) := by
  apply moment (u:=2*u) (v:=2*u+1) _ (by positivity) (by positivity) (by nlinarith)
  rw [mul_comm k u,pow_mul,pow_mul (2*u),pow_mul 2 2,← mul_pow,← mul_pow]
  exact Nat.pow_le_pow_left (by linarith [double_power pu]) _

end Knowing.Encoder
