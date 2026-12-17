import Knowing.ProfileStep

/-! # Factorial savings for both directions of the code -/

noncomputable section
namespace Knowing.GraphCode
open Finset
open scoped Classical

/-- Lower and upper masses relative to the unordered count. -/
structure Band (r lo hi : ℝ) : Prop where
  cost : 0 ≤ r
  low : 0 ≤ lo
  high : 0 ≤ hi
  lower : 1-r ≤ lo
  upper : (1-r)*hi ≤ 1

variable {r s l h a b : ℝ}

theorem Band.unit : Band 0 1 1 := by constructor <;> norm_num

theorem Band.combine (x : Band r l h) (y : Band s a b) : Band (r+s) (l*a) (h*b) := by
  refine ⟨add_nonneg x.cost y.cost,mul_nonneg x.low y.low,mul_nonneg x.high y.high,?_,?_⟩
  · by_cases t : 1 ≤ r+s
    · exact le_trans (sub_nonpos.mpr t) (mul_nonneg x.low y.low)
    have bound := mul_le_mul x.lower y.lower (by linarith [x.cost]) x.low
    nlinarith [mul_nonneg x.cost y.cost]
  by_cases t : 1 ≤ r+s
  · exact le_trans (mul_nonpos_of_nonpos_of_nonneg (sub_nonpos.mpr t)
      (mul_nonneg x.high y.high)) zero_le_one
  have bound := mul_le_mul x.upper y.upper (mul_nonneg (by linarith [x.cost]) y.high) zero_le_one
  calc
    _ ≤ (1-r)*(1-s)*(h*b) :=
      mul_le_mul_of_nonneg_right (by nlinarith [mul_nonneg x.cost y.cost]) (mul_nonneg x.high y.high)
    _ = (1-r)*h*((1-s)*b) := by ring
    _ ≤ _ := by simpa using bound

theorem Band.more (x : Band r l h) (e : r ≤ s) : Band s l h :=
  ⟨x.cost.trans e,x.low,x.high,(sub_le_sub_left e 1).trans x.lower,
    (mul_le_mul_of_nonneg_right (sub_le_sub_left e 1) x.high).trans x.upper⟩

theorem Band.extend (x : Band r l h) (e : 0 ≤ s) (lo : 0 ≤ a) (hi : 0 ≤ b)
    (left : (1-s)*l ≤ a) (right : b ≤ (1+s)*h) : Band (r+s) a b := by
  refine ⟨add_nonneg x.cost e,lo,hi,?_,?_⟩
  · by_cases t : 1 ≤ r+s
    · exact le_trans (sub_nonpos.mpr t) lo
    have bnd := mul_le_mul_of_nonneg_left x.lower (by linarith [x.cost] : 0 ≤ 1-s)
    nlinarith [mul_nonneg x.cost e]
  by_cases t : 1 ≤ r+s
  · exact le_trans (mul_nonpos_of_nonpos_of_nonneg (sub_nonpos.mpr t) hi) zero_le_one
  calc
    _ ≤ (1-(r+s))*((1+s)*h) := mul_le_mul_of_nonneg_left right (by linarith)
    _ = (1-(r+s))*(1+s)*h := by ring
    _ ≤ (1-r)*h := mul_le_mul_of_nonneg_right (by nlinarith [mul_nonneg x.cost e]) x.high
    _ ≤ 1 := x.upper

variable {α : Type} [Fintype α] {n : ℕ} {w : α → ℝ}

variable {z : ℝ}

def strictMass (w : α → ℝ) (n : ℕ) :=
  (n.factorial:ℝ) * ∑ s ∈ rows α n, once w s

def weakMass (w : α → ℝ) (n : ℕ) :=
  (n.factorial:ℝ) * ∑ s ∈ rows α n, mass w s

theorem factorial_savings (pos : ∀ x, 0 ≤ w x) (total : ∑ x, w x = 1)
    (bound : ∀ x, w x ≤ z) (hz : 0 ≤ z) (n : ℕ) :
    Band ((n.choose 2:ℝ)*z) (strictMass w n) (weakMass w n) := by
  induction n with
  | zero =>
    have empty : ((∅ : Sym α 0) : Multiset α) = 0 := rfl
    simpa [strictMass,weakMass,rows,once,mass,empty] using Band.unit
  | succ n ih =>
    have a := mul_le_mul_of_nonneg_left (strict_step pos total bound n)
      (Nat.cast_nonneg (α:=ℝ) n.factorial)
    have b := mul_le_mul_of_nonneg_left (weak_step pos total bound n)
      (Nat.cast_nonneg (α:=ℝ) n.factorial)
    rw [Nat.choose_succ_succ,Nat.choose_one_right,add_comm n,Nat.cast_add,add_mul]
    apply ih.extend (by positivity)
    · exact mul_nonneg (Nat.cast_nonneg _) (sum_nonneg fun s _ => once_pos pos s)
    · exact mul_nonneg (Nat.cast_nonneg _) (sum_nonneg fun s _ => nonnegative pos s)
    · simp only [strictMass,Nat.factorial_succ,Nat.cast_mul,Nat.cast_add,Nat.cast_one]
      linarith only [a]
    simp only [weakMass,Nat.factorial_succ,Nat.cast_mul,Nat.cast_add,Nat.cast_one]
    linarith only [b]

end Knowing.GraphCode
