import Knowing.SplitCost
import Knowing.CliqueLimit

/-! # Bounding the bit checks by a constant times the number of half-symbols -/

noncomputable section
namespace Knowing.Packing.Split
open Finset Inversions
open scoped Classical

open Cslib.Circuits.Monotone.RealWPluck
variable {v l A : ℕ}

theorem radix_square (v : ℕ) :
    2^v ≤ (radix v)^2 ∧ (radix v)^2 ≤ 2 * 2^v := by
  rw [radix,← pow_mul,← pow_succ']
  constructor <;> exact Nat.pow_le_pow_right (by decide) (by omega)

private theorem doubles (v : ℕ) (lo : 8 ≤ v) :
    1+(v+2)*((v+2)^2+(v+2)) ≤ 2*(1+v*(v^2+v)) := by
  have e := Nat.mul_le_mul_left (v^2) lo
  have f := Nat.mul_le_mul_left v lo
  linarith only [e,f,lo]

theorem labels (v : ℕ) : 1+v*(v^2+v) ≤ 2048 * radix v := by
  induction v using Nat.strong_induction_on with
  | ind v ih =>
    by_cases small : v ≤ 9
    · have pos : 0 < radix v := by unfold radix; positivity
      have lim : 1+v*(v^2+v) ≤ 1+9*(9^2+9) := by gcongr
      omega
    obtain ⟨j,rfl⟩ : ∃ j, v = j+2 := ⟨v-2,by omega⟩
    have h := ih j (by omega)
    have eq : radix (j+2) = radix j * 2 := by
      unfold radix
      rw [show (j+2+1)/2 = (j+1)/2 + 1 by omega,pow_succ]
    rw [eq]
    exact (doubles j (by omega)).trans (by omega)

theorem checks_le (v : ℕ) : checks v ≤ 2048 * 2^v * radix v :=
  (Nat.mul_le_mul_left (2^v) (labels v)).trans_eq (by ring)

theorem area (l A : ℕ) (pos : 0 < A) :
    needed l ≤ space l A ∧ space l A ≤ 8194 * A * hrQ 2 l * radix (hrBits 2 l) := by
  let q := hrQ 2 l
  let r := radix (hrBits 2 l)
  have h : checks (hrBits 2 l) ≤ 2048*q*r := checks_le _
  have rp : 0 < r := by unfold r radix; positivity
  have lim : q ≤ A*q*r :=
    (Nat.le_mul_of_pos_left q pos).trans (Nat.le_mul_of_pos_right _ rp)
  have le : q*r ≤ A*q*r := Nat.mul_le_mul_right _ (Nat.le_mul_of_pos_left q pos)
  change 2*q+_ ≤ 2*A*q*r+4*_ ∧ 2*A*q*r+4*_ ≤ 8194*A*q*r
  constructor <;> linarith


theorem area_sq (l A : ℕ) (pos : 0 < A) :
    (space l A)^2 ≤ 2 * (8194:ℕ)^2 * A^2 * (hrQ 2 l)^3 := by
  have r : (radix (hrBits 2 l))^2 ≤ 2 * hrQ 2 l := (radix_square _).2
  apply le_trans (Nat.pow_le_pow_left (area l A pos).2 2)
  rw [mul_pow]
  exact (Nat.mul_le_mul_left _ r).trans_eq (by ring)

theorem digits_five (x : ℕ) : digits (5*x) ≤ 4*digits x := by
  have r : 5*x ≤ 2^(3+digits x) := by
    rw [pow_add]
    exact Nat.mul_le_mul (by decide) (digits_limit x).le
  have h := Nat.log_mono_right (b:=2) r
  rw [Nat.log_pow (by decide)] at h
  unfold digits at *
  omega

theorem alphabet_five (x : ℕ) :
    hrQ 2 (5*digits x) ≤ 163840*(digits x * digits (digits x)) := by
  apply le_trans (alphabet_small (by have := digits_pos x; omega))
  exact (Nat.mul_le_mul_left _ (digits_five (digits x))).trans_eq (by ring)

end Knowing.Packing.Split
