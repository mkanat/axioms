import Knowing.SplitHeight

/-! # The two-thirds exponent for monotone CLIQUE on n vertices -/

noncomputable section
namespace Knowing.Packing.Split
open Finset Inversions
open scoped Classical

open Cslib.Circuits.Monotone.RealWPluck
variable {n k s b t : ℕ}

def costFactor : ℕ := 4 * 8194^2 * 163840^3

theorem price (fit : k ≤ n) (solve : solves n k s b) :
    (min k (n-k))^2 < costFactor * 2^b * (digits s * digits (digits s))^3 := by
  let l := 5 * digits s
  let A := radix b
  have pos : 0 < A := by unfold A radix; positivity
  have big : 10 ≤ l := by unfold l; have := digits_pos s; omega
  have notFit : min k (n-k) < space l A := by
    by_contra! good
    obtain ⟨h,g⟩ := le_min_iff.mp good
    have small := cost big (radix_square b).1 ((area l A pos).1.trans h) g fit solve
    have far : 2*s < 4^(1*digits s) := polynomial_size (by decide) (by simp)
    exact far.not_ge ((Nat.pow_le_pow_right (by decide) (by unfold l; omega)).trans small)
  have cap := area_sq l A pos
  apply lt_of_lt_of_le (Nat.pow_lt_pow_left notFit (by decide : 2 ≠ 0)) (cap.trans ?_)
  have r := Nat.mul_le_mul (Nat.mul_le_mul_left (2 * 8194^2) (radix_square b).2)
    (Nat.pow_le_pow_left (alphabet_five s) 3)
  exact r.trans_eq (by unfold costFactor; ring)

theorem half_price (large : 2 ≤ n) (solve : solves n ((n+1)/2) s b) :
    n^2 < 2^84 * 2^b * (digits s * digits (digits s))^3 := by
  let h := min ((n+1)/2) (n-(n+1)/2)
  have small := price (by omega) solve
  have mul := Nat.mul_lt_mul_of_pos_left small (show 0 < 9 by decide)
  have le : n ≤ 3 * h := by unfold h; omega
  calc
    _ ≤ (3*h)^2 := Nat.pow_le_pow_left le _
    _ = 9*h^2 := by ring
    _ < 9 * (costFactor * 2^b * (digits s * digits (digits s))^3) := mul
    _ ≤ _ := by rw [← mul_assoc,← mul_assoc]; gcongr; decide

/-- In particular take t of order n^(2/3)/log n. -/
theorem monotone_half (large : 2 ≤ n) (range : t+2 ≤ n)
    (fits : 2^84 * ((t+2)*digits n)^3 ≤ n^2)
    (solve : solves n ((n+1)/2) s 0) : 2^t < s := by
  by_contra! small
  have short : digits s ≤ t+2 := by
    have h := Nat.log_mono_right (b:=2) small
    rw [Nat.log_pow (by decide)] at h
    exact Nat.add_le_add_right h _
  have second : digits (digits s) ≤ digits n :=
    Nat.add_le_add_right (Nat.log_mono_right (short.trans range)) _
  have x := half_price large solve
  rw [pow_zero,mul_one] at x
  exact x.not_ge (le_trans (Nat.mul_le_mul_left _
    (Nat.pow_le_pow_left (Nat.mul_le_mul short second) _)) fits)

end Knowing.Packing.Split
