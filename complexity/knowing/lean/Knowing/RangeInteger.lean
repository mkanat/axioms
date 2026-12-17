import Mathlib.Tactic.Linarith
import Mathlib.Tactic.Ring
import Mathlib.Data.Nat.Basic

/-! # Counting the bits in an unbounded range asymmetric numeral system -/

noncomputable section
namespace Knowing.SpectralCode
structure Symbol where
  start : ℕ
  size : ℕ
  total : ℕ
  pos : 0 < size
  fit : start + size ≤ total

namespace Symbol

def push (s : Symbol) (x : ℕ) :=
  s.start + x % s.size + s.total * (x / s.size)

theorem read (s : Symbol) (x : ℕ) :
    s.start ≤ s.push x % s.total ∧ s.push x % s.total < s.start+s.size ∧
    s.size * (s.push x / s.total) + (s.push x % s.total - s.start) = x := by
  have r := Nat.mod_lt x s.pos
  have p := s.pos
  have f := s.fit
  have h : s.start + x % s.size < s.total := by omega
  unfold push
  rw [Nat.add_mul_mod_self_left,Nat.mod_eq_of_lt h,Nat.add_mul_div_left _ _
    (show 0 < s.total by omega),Nat.div_eq_of_lt h,zero_add,Nat.add_sub_cancel_left]
  exact ⟨by omega,by omega,Nat.div_add_mod x _⟩

theorem cost (s : Symbol) (x : ℕ) :
    s.push x * s.size ≤ (x+s.size)*s.total := by
  have r := Nat.mod_lt x s.pos
  have f := s.fit
  have h : s.start + x % s.size ≤ s.total := by omega
  unfold push
  nlinarith only [Nat.mul_le_mul_right s.size h,
    Nat.mul_le_mul_right s.total (Nat.mul_div_le x s.size)]

end Symbol

def packed : List Symbol → ℕ
  | [] => 0
  | s :: more => s.push (packed more)

def numerators (l : List Symbol) := (l.map Symbol.size).prod
def denominators (l : List Symbol) := (l.map Symbol.total).prod
def overhead (l : List Symbol) := (l.map Symbol.size).sum

/-- After multiplying by the exact modeling probability, only
a sum of local masses remains. -/
theorem length_bound (l : List Symbol) : numerators l ≤ denominators l ∧
    packed l * numerators l ≤ overhead l * denominators l := by
  induction l with
  | nil => simp [numerators,denominators,overhead,packed]
  | cons s l ih =>
    change s.size*numerators l ≤ s.total*denominators l ∧
      s.push (packed l)*(s.size*numerators l) ≤ (s.size+overhead l)*(s.total*denominators l)
    have f := s.fit
    refine ⟨Nat.mul_le_mul (by omega) ih.1, ?_⟩
    nlinarith only [Nat.mul_le_mul_right (numerators l) (s.cost (packed l)),
      Nat.mul_le_mul_left s.total ih.2,Nat.mul_le_mul_left (s.total*s.size) ih.1]

end Knowing.SpectralCode
