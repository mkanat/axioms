import Knowing.TwoThirds
import Knowing.RealTable

/-! # Finite bounds for real gates and for randomized circuits with negations -/

noncomputable section
namespace Knowing.Packing.Split
open Finset Inversions
open scoped Classical

variable {n k s b t : ℕ} {p q : ℝ}

theorem boost (x : ℕ) : 12 * (2^digits x)^2 < 4^(5*digits x) := by
  have pos := digits_pos x
  calc
    _ < 2^4 * (2^digits x)^2 := Nat.mul_lt_mul_of_pos_right (by decide) (by positivity)
    _ = 2^(4 + digits x*2) := by rw [pow_add,pow_mul]
    _ ≤ 2^(2*(5*digits x)) := Nat.pow_le_pow_right (by decide) (by omega)
    _ = _ := by rw [pow_mul]; rfl

theorem real_price (fit : k ≤ n) (solve : solvesReal n k s p q) (gap : 1 ≤ 3*(p-q)) :
    (min k (n-k))^2 < costFactor * (digits s * digits (digits s))^3 := by
  let l := 5*digits s
  have big : 10 ≤ l := by unfold l; have := digits_pos s; omega
  have short : min k (n-k) < space l 1 := by
    by_contra! a
    obtain ⟨roles,room⟩ := le_min_iff.mp a
    have win := cost_real_random big ((area l 1 (by decide)).1.trans roles) room fit solve
    have small : (4:ℝ)^l ≤ 3*(s+1) := by
      linarith only [win,mul_le_mul_of_nonneg_right gap (show (0:ℝ) ≤ 4^l by positivity)]
    have t : 4^l ≤ 3*(s+1) := by exact_mod_cast small
    have high := digits_limit s
    have contradiction : 4^l ≤ 12*(2^digits s)^2 := t.trans (by nlinarith)
    exact (boost s).not_ge contradiction
  simpa using shortfall (n:=n) (k:=k) s 0 short

theorem real_half (large : 2 ≤ n) (range : t+2 ≤ n)
    (fits : 2^84 * ((t+2)*digits n)^3 ≤ n^2)
    (solve : solvesReal n ((n+1)/2) s p q) (gap : 1 ≤ 3*(p-q)) : 2^t < s := by
  have g := real_price (by omega) solve gap
  have a := specialize_half (b:=0) (s:=s) large (by simpa using g)
  exact exponent range fits (by simpa using a)

def adjusted (s b : ℕ) := 2^b*(s+1)

theorem tiny (s b : ℕ) :
    6*2^b*((b+1)*(s+1)+1) ≤ 4^(5*digits (adjusted s b)) := by
  have big : b+1 ≤ 2^b := Nat.lt_pow_self (by decide : 1 < 2)
  have size : 2^b ≤ adjusted s b := Nat.le_mul_of_pos_right _ (by omega)
  have small : (b+1)*(s+1) ≤ adjusted s b := Nat.mul_le_mul_right _ big
  have pos : 0 < adjusted s b := by unfold adjusted; positivity
  have h := digits_limit (adjusted s b)
  apply le_trans _ (boost _).le
  calc
    _ ≤ 6*(2^digits (adjusted s b))*(2*(2^digits (adjusted s b))) :=
      Nat.mul_le_mul (Nat.mul_le_mul_left _ (size.trans h.le)) (by omega)
    _ = _ := by ring


theorem random_price (fit : k ≤ n) (solve : solvesRandom n k s b p q)
    (gap : 1 ≤ 3*(p-q)) :
    let x := adjusted s b
    (min k (n-k))^2 < costFactor * 2^(b+4) * (digits x * digits (digits x))^3 := by
  let x := adjusted s b
  let A := radix (b+4)
  let l := 5*digits x
  have big : 10 ≤ l := by unfold l; have := digits_pos x; omega
  have pos : 0 < A := by unfold A radix; positivity
  apply shortfall
  by_contra! good
  obtain ⟨role,room⟩ := le_min_iff.mp good
  have win := cost_random big pos ((area l A pos).1.trans role) room fit solve
  have small : 6 * error s b ((4:ℝ)^l)⁻¹ ≤ 1 := by
    have h : (6:ℝ)*2^b*((((b+1)*(s+1) : ℕ) : ℝ)+1) ≤ 4^l := by
      exact_mod_cast (show 6*2^b*((b+1)*(s+1)+1) ≤ 4^l from tiny s b)
    unfold error
    rw [← mul_assoc,← mul_assoc,← div_eq_mul_inv,div_le_one (by positivity)]
    exact h
  have size : (6:ℝ)*2^b ≤ (A:ℝ)^2 := by
    have le : 6*2^b ≤ A^2 := by
      apply le_trans _ (radix_square (b+4)).1
      rw [pow_add,mul_comm]
      exact Nat.mul_le_mul_left _ (by decide)
    exact_mod_cast le
  have nneg : (0:ℝ) ≤ (A:ℝ)^2 := sq_nonneg _
  linarith only [win,mul_le_mul_of_nonneg_left small nneg,
    mul_le_mul_of_nonneg_left gap nneg,size]

end Knowing.Packing.Split
