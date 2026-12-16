import Knowing.CliqueRoom
import Knowing.Ceiling
import Knowing.SuccessScale

/-! # Logarithmic losses in the NOT-gate bound -/

noncomputable section
namespace Knowing.Packing
open Finset Inversions
open scoped Classical

open Cslib.Circuits.Monotone.RealWPluck
variable {x l d u : ℕ}

def digits (u : ℕ) := Nat.log 2 u + 2

theorem digits_pos (x : ℕ) : 2 ≤ digits x := Nat.le_add_left _ _

theorem digits_limit (x : ℕ) : x < 2^digits x := by
  apply (Nat.lt_pow_succ_log_self (b:=2) (by decide) x).trans_le
  exact Nat.pow_le_pow_right (by decide) (Nat.le_succ _)

theorem digits_mul (le : l ≤ x^2) : digits l ≤ 3*digits x := by
  have large : l ≤ 2^(digits x * 2) := by
    rw [pow_mul]
    exact le.trans (Nat.pow_le_pow_left (digits_limit x).le _)
  have h := Nat.log_mono_right (b:=2) large
  rw [Nat.log_pow (by decide)] at h
  unfold digits at *
  omega

theorem alphabet_small (lo : 10 ≤ l) :
    hrQ 2 l ≤ 8192 * l * digits l := by
  have m : hrM 2 l + hrB 2 l ≤ 14 * digits l := by
    have h := Nat.log_le_self 2 (hrM 2 l)
    unfold hrB hrM hrL digits at *
    omega
  have c : hrR 2 l ≤ 336 * l * digits l :=
    (Nat.mul_le_mul_left (24*l) m).trans_eq (by ring)
  have q : hrQ 2 l = 8 * 2 ^ Nat.clog 2 (hrR 2 l) := by
    unfold hrQ hrBits
    rw [pow_add]
    rfl
  have extra : 1 ≤ l * digits l := Nat.mul_pos (by omega) (by have := digits_pos l; omega)
  rw [q]
  linarith only [extra,c,Fast.round_le (hrR 2 l)]

theorem alphabet_bound (lo : 10 ≤ l) (le : l ≤ x^2) :
    hrQ 2 l ≤ 32768 * l * digits x ∧ hrBits 2 l ≤ 11 * digits x := by
  have a : hrQ 2 l ≤ 32768 * l * digits x := by
    refine (alphabet_small lo).trans ?_
    have h := Nat.mul_le_mul_left (8192*l) (digits_mul le)
    linarith [Nat.zero_le (l*digits x)]
  refine ⟨a,?_⟩
  apply (Nat.pow_le_pow_iff_right (by decide : 1 < 2)).mp
  have lpow : l ≤ 2^(digits x * 2) := by
    rw [pow_mul]
    exact le.trans (Nat.pow_le_pow_left (digits_limit x).le _)
  refine a.trans ((Nat.mul_le_mul (Nat.mul_le_mul_left _ lpow)
    (Nat.lt_pow_self (n:=digits x) (by decide : 1 < 2)).le).trans ?_)
  rw [show (32768:ℕ) = 2^15 by decide,← pow_add,← pow_add]
  exact Nat.pow_le_pow_right (by decide) (by have := digits_pos x; omega)


theorem side_sq (lo : 10 ≤ l) : (sideLength l)^2 ≤ 4*l := by
  unfold sideLength
  nlinarith [Nat.sqrt_le' l,Nat.sqrt_pos.mpr (show 0 < l by omega)]

theorem few_bits {v g : ℕ} (pos : 0 < d) (gp : 0 < g) (lo : 10 ≤ d*x) (bound : v ≤ 11*g)
    (small : 1000000*d*g^2 ≤ x) :
    extra v (sideLength (d*x)) + 2 ≤ x := by
  have a : 1000000*g^2 ≤ x := by
    have f := Nat.mul_le_mul_right (g^2) (Nat.mul_le_mul_left 1000000 pos)
    omega
  have b : 2*(8*v^2 + 3*v + 6) ≤ x := by
    nlinarith only [a,Nat.pow_le_pow_left bound 2,bound,show 1 ≤ g by omega,
      show g ≤ g^2 by nlinarith]
  have c : (4 * sideLength (d*x) * v)^2 ≤ x^2 := by
    rw [mul_pow,mul_pow]
    have p := Nat.mul_le_mul (Nat.mul_le_mul_left (4^2) (side_sq lo))
      (Nat.pow_le_pow_left bound 2)
    exact p.trans (by
      have e := Nat.mul_le_mul_right x small
      nlinarith only [e,Nat.zero_le (d*x*g^2)])
  have e : 4 * sideLength (d*x) * v ≤ x := by nlinarith only [c]
  unfold extra
  linarith only [b,e]


theorem many_digits {C : ℕ} (large : 2^C ≤ x) : C ≤ digits x := by
  have h := Nat.log_mono_right (b:=2) large
  rw [Nat.log_pow (by decide)] at h
  exact h.trans (Nat.le_add_right _ 2)

theorem square_limit (C : ℕ) : ∃ N : ℕ, ∀ x ≥ N, C*(digits x)^2 ≤ x := by
  obtain ⟨N,h⟩ := Isolation.polylog 3
  refine ⟨max N (2^C),fun x hx => ?_⟩
  obtain ⟨n,l⟩ := max_le_iff.mp hx
  calc
    _ ≤ digits x * (digits x)^2 := Nat.mul_le_mul_right _ (many_digits l)
    _ = (digits x)^3 := by ring
    _ ≤ x := (h x n).le

theorem polynomial_size {s : ℕ} (pos : 0 < d) (bound : s ≤ u^d) :
    2*s < 4^(d*digits u) := by
  have h : s ≤ 2^(d*digits u) := by
    rw [mul_comm,pow_mul]
    exact bound.trans (Nat.pow_le_pow_left (digits_limit u).le _)
  have le : 2 ≤ d*digits u := by simpa using Nat.mul_le_mul pos (digits_pos u)
  have lt : 2 < 2^(d*digits u) := lt_of_lt_of_le (by decide : 2 < (2:ℕ)^2)
    (Nat.pow_le_pow_right (by decide) le)
  rw [show (4:ℕ) = 2*2 by decide,mul_pow]
  exact lt_of_le_of_lt (Nat.mul_le_mul_left _ h) (Nat.mul_lt_mul_of_pos_right lt (by positivity))

end Knowing.Packing
