import Knowing.CommonShift

/-! # Exact upper bound on the central seventeen masses -/

noncomputable section
namespace Knowing.SpectralCode
open Finset
open scoped Classical

namespace Alphabet

def exponent (m : ℕ) := m^2 / 512

def top (m : ℕ) := 1024 - (m^2 % 512)

def mass (m : ℕ) : ℝ := (top m : ℝ) / 1024 / 2^exponent m

/-- Central weights on the common denominator 1024 times 2^40. -/
def units (m : ℕ) : ℕ := top m * 2^(40 - exponent m)

def window {R : Type} [Add R] (f : ℕ → R) (s : ℕ) : ℕ → R
  | 0 => f s
  | n+1 => window f s n + f (16*(n+1)-s) + f (16*(n+1)+s)

set_option maxRecDepth 4000 in
theorem table : ∀ s : Shift, 25 * window units s.val 8 ≤ 78 * (1024*2^40) := by
  decide +kernel

theorem relate {m : ℕ} (small : m ≤ 143) :
    mass m * (1024 * 2^40) = (units m : ℝ) := by
  have e : exponent m ≤ 40 := by
    unfold exponent
    have := Nat.pow_le_pow_left small 2
    omega
  have p := pow_add (2:ℝ) (40-exponent m) (exponent m)
  rw [Nat.sub_add_cancel e] at p
  unfold mass units
  push_cast
  rw [p]
  field_simp

theorem narrow (s : Shift) {n : ℕ} (h : n ≤ 8) :
    window mass s.val n * (1024 * 2^40) = ((window units s.val n : ℕ) : ℝ) := by
  have a := s.isLt
  induction n with
  | zero => exact relate (by omega : s.val ≤ 143)
  | succ n ih =>
    simp only [window,add_mul,Nat.cast_add]
    rw [ih (by omega),relate (by omega : 16*(n+1)-s.val ≤ 143),
      relate (by omega : 16*(n+1)+s.val ≤ 143)]

theorem central (s : Shift) : window mass s.val 8 ≤ 78/25 := by
  have h : 25 * ((window units s.val 8 : ℕ) : ℝ) ≤ 78 * (1024 * 2^40) := by
    exact_mod_cast table s
  rw [← narrow s (by decide : 8 ≤ 8)] at h
  linarith

end Alphabet

end Knowing.SpectralCode
