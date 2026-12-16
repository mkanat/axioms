import Knowing.FalseCost

/-! # Balancing the number of sampled edges against the cover cost -/

noncomputable section
namespace Knowing.Packing.Smaller
open Finset
open scoped Classical

variable {m a b c w u d x j : ℕ}

def batch (d m : ℕ) := d + (d/m+1)

/-- a is the table exponent, u the intermediate width exponent,
c the oracle exponent, and w the final width exponent. -/
structure Band (m b a u c w : ℕ) : Prop where
  start : 6 ≤ m
  lo : 32*m+1 ≤ b
  hi : b ≤ 8*m^2
  table : a = 16*m^2
  inside : u+8*m = a
  vertices : c+b = 24*m^2
  output : w+64*m = 2*b

namespace Band
variable (h : Band m b a u c w)
include h

theorem orders : 1 ≤ w ∧ w+5 ≤ u ∧ m ≤ a ∧ u ≤ a ∧ a ≤ c ∧ 2*c ≤ 3*a := by
  obtain ⟨_,_,_,_,_,_,_⟩ := h
  omega

theorem low : 2*(c-u+1)+40*m+4 ≤ a-w-3 := by
  obtain ⟨_,_,_,_,_,_,_⟩ := h
  omega

theorem gap : c-u+1 ≤ 10*m^2 := by
  obtain ⟨_,_,_,_,_,_,_⟩ := h
  omega

theorem cover_exp (d : ℕ) :
    (8*m+2)*d ≤ (8*m-2)*batch d m := by
  have pos : 0 < m := by have := h.start; omega
  have e := Nat.lt_mul_div_succ d pos
  have le := Nat.mul_le_mul_right (d/m+1) (show 4*m ≤ 8*m-2 by omega)
  have sub : 8*m+2 = (8*m-2)+4 := by omega
  rw [batch,mul_add,sub,add_mul]
  linarith only [e,le]

theorem sample_exp (dm : m ≤ d) :
    (c-u+1)*(2*batch d m) + 4*d ≤ (a-w-3)*d := by
  let f := d/m+1
  have mhi : m*f ≤ 2*d := by
    unfold f
    rw [mul_add,mul_one]
    have := Nat.mul_div_le d m
    omega
  have bound : (c-u+1)*(2*f) ≤ 40*m*d := by
    apply (Nat.mul_le_mul_right _ h.gap).trans
    linarith only [Nat.mul_le_mul_left m mhi]
  change (c-u+1)*(2*(d+f)) + 4*d ≤ _
  linarith only [bound,Nat.mul_le_mul_right d h.low]

theorem fit (g : Window x j a) : m ≤ x^u ∧ x^w ≤ x^u ∧ x^u ≤ x^a ∧ x^a ≤ x^c := by
  obtain ⟨_,_,_,_,_,_⟩ := h.orders
  have := g.far
  exact ⟨le_trans (by omega : m ≤ x) (g.power (by omega)),Nat.pow_le_pow_right g.pos (by omega),
    Nat.pow_le_pow_right g.pos (by omega),Nat.pow_le_pow_right g.pos (by omega)⟩

theorem room (g : Window x j a) :
    depth j a * x^(8*m-2) * x^u ≤ 2*x^a := by
  apply (Nat.mul_le_mul_right _ (Nat.mul_le_mul_right _ g.shallow)).trans
  rw [← pow_succ',← pow_add]
  have := h.inside
  have := h.start
  exact (Nat.pow_le_pow_right g.pos (by omega : 8*m-2+1+u ≤ a)).trans (by omega)

end Band

end Knowing.Packing.Smaller
