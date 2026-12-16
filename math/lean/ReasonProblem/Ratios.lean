import Mathlib.Algebra.Order.Ring.Int
import ReasonProblem.Counting
import Mathlib.Algebra.Order.Field.Rat
import Mathlib.Tactic.Ring

/-! Finite descriptions for signed differences and ratios. -/
namespace ReasonProblem.Numbers
open Counting

structure Balance where
  credit : Count
  debit : Count

def net (x : Balance) : ℤ := (standard x.credit : ℤ) - standard x.debit

def record (z : ℤ) : Balance := ⟨standard.symm z.toNat, standard.symm (-z).toNat⟩

@[simp] theorem net_record (z : ℤ) : net (record z) = z := by
  simp only [net, record, Equiv.apply_symm_apply, Int.toNat_sub_toNat_neg]

theorem balance_eq (x y : Balance) : net x = net y ↔
    plus x.credit y.debit = plus y.credit x.debit := by
  rw [← standard.injective.eq_iff, standard_plus, standard_plus]
  unfold net
  omega

def opposite (x : Balance) : Balance := ⟨x.debit, x.credit⟩
def sum (x y : Balance) : Balance :=
  ⟨plus x.credit y.credit, plus x.debit y.debit⟩
def product (x y : Balance) : Balance :=
  ⟨plus (times x.credit y.credit) (times x.debit y.debit),
   plus (times x.credit y.debit) (times x.debit y.credit)⟩
def scale (x : Balance) (d : Count) : Balance :=
  ⟨times x.credit d, times x.debit d⟩

@[simp] theorem opposite_net (x : Balance) : net (opposite x) = -net x := by
  simp [net, opposite]

@[simp] theorem sum_net (x y : Balance) : net (sum x y) = net x + net y := by
  simp [net, sum, standard_plus]
  ring

@[simp] theorem product_net (x y : Balance) : net (product x y) = net x * net y := by
  simp [net, product, standard_plus, standard_times]
  ring

@[simp] theorem scale_net (x : Balance) (d : Count) :
    net (scale x d) = net x * standard d := by
  simp [net, scale, standard_times, sub_mul]

structure Ratio where
  top : Balance
  bottom : Count
  pos : 0 < standard bottom

def value (x : Ratio) : ℚ := net x.top / (standard x.bottom : ℚ)
def write (q : ℚ) : Ratio :=
  ⟨record q.num, standard.symm q.den, by simpa using q.den_pos⟩

@[simp] theorem value_write (q : ℚ) : value (write q) = q := by
  simp [value, write, Rat.num_div_den]

theorem pos (x : Ratio) : (0 : ℚ) < standard x.bottom := by exact_mod_cast x.pos

theorem cross (x y : Ratio) :
    value x = value y ↔ net (scale x.top y.bottom) = net (scale y.top x.bottom) := by
  rw [value, value, div_eq_div_iff (pos x).ne' (pos y).ne', scale_net, scale_net]
  norm_cast

theorem less (x y : Ratio) :
    value x < value y ↔ net (scale x.top y.bottom) < net (scale y.top x.bottom) := by
  rw [value, value, div_lt_div_iff₀ (pos x) (pos y), scale_net, scale_net]
  norm_cast

def add (x y : Ratio) : Ratio :=
  ⟨sum (scale x.top y.bottom) (scale y.top x.bottom), times x.bottom y.bottom,
    by rw [standard_times]; exact Nat.mul_pos x.pos y.pos⟩

def mul (x y : Ratio) : Ratio :=
  ⟨product x.top y.top, times x.bottom y.bottom,
    by rw [standard_times]; exact Nat.mul_pos x.pos y.pos⟩

theorem add_value (x y : Ratio) : value (add x y) = value x + value y := by
  simp only [value, add, sum_net, scale_net, standard_times, Int.cast_add,
    Int.cast_mul, Int.cast_natCast, Nat.cast_mul]
  rw [div_add_div _ _ (pos x).ne' (pos y).ne']
  ring

theorem mul_value (x y : Ratio) : value (mul x y) = value x * value y := by
  simp [value, mul, standard_times, div_mul_div_comm]

/-- Multiply top and bottom of the reciprocal by the old numerator.
The squared denominator then has a positive count. -/
def reciprocal (x : Ratio) (h : net x.top ≠ 0) : Ratio :=
  ⟨scale x.top x.bottom, standard.symm ((net x.top)^2).toNat, by
    rw [Equiv.apply_symm_apply]
    have := lt_of_le_of_ne (sq_nonneg (net x.top)) (pow_ne_zero 2 h).symm
    omega⟩

theorem reciprocal_value (x : Ratio) (h : net x.top ≠ 0) :
    value (reciprocal x h) = (value x)⁻¹ := by
  have hn : (net x.top : ℚ) ≠ 0 := by exact_mod_cast h
  simp only [value, reciprocal, scale_net, Int.cast_mul, Int.cast_natCast,
    Equiv.apply_symm_apply, inv_div]
  have sq : (((net x.top ^ 2).toNat : ℕ) : ℚ) = (net x.top : ℚ)^2 := by
    exact_mod_cast Int.toNat_of_nonneg (sq_nonneg (net x.top))
  rw [sq, div_eq_div_iff (pow_ne_zero 2 hn) hn]
  ring

end ReasonProblem.Numbers
