import Knowing.GrowthWindow

/-! # Choosing the two Bernoulli distributions and the error per round -/

noncomputable section
namespace Knowing.Packing.Smaller
open Finset
open scoped Classical

open Cslib.Circuits.Monotone.RealWPluck

variable {x j a u T R w : ℕ}

def sampleNoise (eq : x = 2^j) (up : 0 < u) (rp : 0 < R)
    (bound : 6*(T+j*a+2)*u ≤ R) : Noise (2*x^a) where
  p := 1/u
  eps := 1/2^T
  R := R
  pos := by positivity
  one := (div_le_one (by positivity)).mpr (by exact_mod_cast up)
  tiny := by positivity
  scale := rp
  spread := by
    have l : ⌈1 / (1 / 2^T : ℝ)⌉₊ * (2*x^a) = 2^(T+j*a+1) := by
      have k : ⌈1 / (1 / 2^T : ℝ)⌉₊ = 2^T := by
        rw [one_div_one_div,← (show ((2 : ℕ):ℝ) = 2 by norm_num),← Nat.cast_pow,Nat.ceil_natCast]
      rw [k,eq,← pow_mul,← pow_succ',← pow_add]
      congr 1
    rw [l,Nat.log_pow (by decide),div_div_eq_mul_div,div_one]
    exact_mod_cast bound

namespace Window
variable (g : Window x j a)
include g

theorem small_log : j*a+2 ≤ x := by
  have h := g.spare
  rw [mul_add j,mul_one] at h
  omega

def tailNoise (g : Window x j a) : Noise (2*x^a) :=
  sampleNoise (T:=5) (R:=x^2) (u:=8) g.eq (by decide) (pow_pos g.pos _) (by
    have b : 6*(5+j*a+2)*8 ≤ x := by
      have h := g.spare
      rw [mul_add j,mul_one] at h
      omega
    exact b.trans (g.power (by decide)))

theorem finish : Nonempty (TableFinish (x^a)) := by
  have pos := g.pos
  have lo := g.large
  have large := g.high
  refine ⟨⟨g.tailNoise,x^(a-2),by positivity,?_,?_,?_,?_,?_⟩⟩
  · change x^(a-2)*x^2 ≤ _
    rw [← pow_add,Nat.sub_add_cancel (by omega)]
    exact g.alphabet.1
  · change 32*x^2 ≤ _
    apply le_trans _ g.alphabet.1
    apply (Nat.mul_le_mul_right (x^2) (by omega : 32 ≤ x)).trans
    rw [← pow_succ']
    exact Nat.pow_le_pow_right g.pos (by omega)
  · apply (Nat.mul_le_mul (by omega : 32 ≤ x) g.multiplicities).trans
    rw [← pow_succ',← pow_mul]
    exact Nat.pow_le_pow_right g.pos (by omega)
  · change (1:ℝ)/2^5+1/2^5 ≤ _
    norm_num
  change rate (1/8) 2 ≤ _
  norm_num [rate,mix]

def mainNoise (g : Window x j a) (w : ℕ) : Noise (2*x^a) :=
  sampleNoise (T:=x*x^w) (R:=x^(w+3)) (u:=8*x) g.eq
    (Nat.mul_pos (by decide) g.pos) (pow_pos g.pos _) (by
      have b : j*a+2 ≤ x*x^w := g.small_log.trans (Nat.le_mul_of_pos_right _ (pow_pos g.pos _))
      have m := Nat.mul_le_mul_right (8*x)
        (by omega : 6*(x*x^w+j*a+2) ≤ 12*(x*x^w))
      exact m.trans (by
        rw [show 12*(x*x^w)*(8*x) = 96*x^(w+2) by rw [pow_add]; ring, pow_succ x (w+2),
          mul_comm (x^(w+2))]
        exact Nat.mul_le_mul_right _ (by have := g.high; omega)))

end Window

end Knowing.Packing.Smaller
