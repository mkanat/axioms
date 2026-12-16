import Knowing.MajorityAdvice

/-! # A decreasing bound on the number of surviving words -/

noncomputable section
namespace Knowing.Advice
open Finset
open scoped Classical

open Patterns
variable {X : Type} {R : Rules X} {k h s n : ℕ}

def target (s : ℕ) := (4^s-1)/3^s+1

theorem target_pos (s : ℕ) : 0 < target s := Nat.succ_pos _

theorem below : n < target s ↔ n*3^s < 4^s := by
  unfold target
  rw [Nat.lt_succ_iff,Nat.le_div_iff_mul_le (by positivity)]
  have : 0 < 4^s := by positivity
  omega

theorem target_bound (s : ℕ) : target s ≤ 2^s := by
  by_contra! more
  have v := below.mp more
  rw [← mul_pow] at v
  exact v.not_ge (Nat.pow_le_pow_left (by decide) _)

def Profile (R : Rules X) (h : ℕ) :=
  ∀ Y : Finset X, Y.card = h → (answers R Y).card < target h

theorem Profile.narrow (ok : Profile R (s+1)) : Narrow R s (target s) := by
  intro Y size
  have u := below.mp (ok Y size)
  have v : 4^s ≤ target s * 3^s :=
    le_of_not_gt fun e => Nat.lt_irrefl _ (below.mpr e)
  rw [pow_succ,pow_succ,← mul_assoc,mul_right_comm _ (3^s),mul_comm (4^s) 4] at u
  apply Nat.le_of_mul_le_mul_right _ (by positivity : 0 < 3^s)
  rw [mul_comm 3,mul_assoc 4]
  exact u.le.trans (Nat.mul_le_mul_left _ v)

def Uniform (R : Rules X) (h : ℕ) := ∀ p ∈ R, p.1.card = h

theorem Profile.covers (ok : Profile R h) (same : Uniform R h) : Covers R h := by
  intro Y size
  by_contra! none
  have e : answers R Y = Y.powerset := by
    ext z
    simp only [answers,mem_filter,and_iff_left_iff_imp]
    intro hz p hp sub eq
    have e := eq_of_subset_of_card_le sub (size.trans (same p hp).symm).le
    rcases p with ⟨u,v⟩
    change u = Y at e
    subst u
    apply none v _ hp
    change Y ∩ z = v at eq
    rw [← eq]
    exact inter_subset_left
  have t := ok Y size
  rw [e,card_powerset,size] at t
  exact t.not_ge (target_bound _)

/-- Charge each shattered set S the weight 11 to the power
of the number of positions outside S. -/
theorem weighted_width (ok : Covers R k) (Y : Finset X) :
    (answers R Y).card * 11^Y.card ≤ 11^k*12^Y.card := by
  let D := (answers R Y).shatterer
  have small : D ⊆ Patterns.small Y k :=
    shattered Y (Nat.le_succ k) (fun u _ => ok u)
  have pay (S) (m : S ∈ D) : 11^Y.card ≤ 11^k*11^(Y \ S).card := by
    obtain ⟨sub,sz⟩ := mem_small.mp (small m)
    rw [← pow_add,card_sdiff_of_subset sub]
    exact Nat.pow_le_pow_right (by decide) (by omega)
  have eq : 12^Y.card = ∑ S ∈ Y.powerset, 11^(Y \ S).card := by
    simpa using Finset.prod_add (fun _ => (1 : ℕ)) (fun _ => 11) Y
  have sub : D ⊆ Y.powerset := fun _ m => mem_powerset.mpr (mem_small.mp (small m)).1
  have e := sum_le_sum pay
  rw [sum_const,smul_eq_mul,← mul_sum] at e
  rw [eq]
  exact ((Nat.mul_le_mul_right _ (card_le_card_shatterer _)).trans e).trans
    (Nat.mul_le_mul_left _ (sum_le_sum_of_subset_of_nonneg sub (fun _ _ _ => Nat.zero_le _)))

theorem initial_profile (ok : Covers R k) (p : 0 < k) : Profile R (12*k) := by
  intro Y size
  rw [below]
  have e := weighted_width ok Y
  rw [size] at e
  suffices (answers R Y).card * 3^(12*k) * 11^(12*k) < 4^(12*k)*11^(12*k) from
    Nat.lt_of_mul_lt_mul_right this
  rw [mul_right_comm]
  refine lt_of_le_of_lt (Nat.mul_le_mul_right _ e) ?_
  have z := Nat.pow_lt_pow_left
    (show 11 * 12^12 * 3^12 < 4^12 * 11^12 by decide) p.ne'
  simpa only [mul_pow,pow_mul] using z

end Knowing.Advice
