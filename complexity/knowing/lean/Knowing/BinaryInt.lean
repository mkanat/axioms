import Knowing.Segments
import Mathlib.Data.Nat.Bitwise
import Mathlib.Data.Nat.Size

/-!
# Signed binary registers

An integer is either n or -n-1. Record the choice and the ordinary
low-bit-first digits of the natural number n. Reading a negative
integer complements the digits, including the default high digits.
-/

noncomputable section
namespace Knowing.Fast
open Blocks

namespace Binary

def side : ℤ → Bool
  | .ofNat _ => false
  | .negSucc _ => true

def mag : ℤ → ℕ
  | .ofNat n => n
  | .negSucc n => n

def register (x : ℤ) := (side x,(mag x).bits)

theorem inj : Function.Injective Nat.bits := by
  intro a b h
  exact Nat.eq_of_testBit_eq fun i => by rw [Nat.testBit_eq_inth,Nat.testBit_eq_inth,h]

theorem reg_inj : Function.Injective register := by
  intro a b h
  have s := congrArg Prod.fst h
  have k : mag a = mag b := inj (congrArg Prod.snd h)
  cases a <;> cases b <;> simp_all [register,side,mag]

def width (x : ℤ) := (mag x).size

def high (x : ℤ) (k : ℕ) : ℤ :=
  if side x then Int.negSucc (mag x / 2^k) else Int.ofNat (mag x / 2^k)

def digit (x : ℤ) (k : ℕ) := (mag x).testBit k != side x

def attach (x : ℤ) (b : Bool) : ℤ := 2*x + (if b then 1 else 0)

theorem high_zero (x : ℤ) : high x 0 = x := by
  cases x <;> simp [high,mag,side]

theorem high_top {x : ℤ} {k : ℕ} (h : width x ≤ k) :
    high x k = if side x then -1 else 0 := by
  rw [high,Nat.div_eq_of_lt (Nat.size_le.mp h)]
  split <;> rfl

theorem high_le (x : ℤ) (k : ℕ) : (high x k).natAbs ≤ x.natAbs := by
  cases x with
  | ofNat n => exact Nat.div_le_self _ _
  | negSucc n => exact Nat.succ_le_succ (Nat.div_le_self _ _)

theorem attach_high (x : ℤ) (k : ℕ) :
    attach (high x (k+1)) (digit x k) = high x k := by
  cases x with
  | ofNat n =>
    simp only [attach,high,side,mag,digit,Nat.testBit_eq_decide_div_mod_eq,
      pow_succ,← Nat.div_div_eq_div_mul]
    generalize n / 2^k = m
    simp
    split <;> omega
  | negSucc n =>
    simp only [attach,high,side,mag,digit,Nat.testBit_eq_decide_div_mod_eq,
      pow_succ,← Nat.div_div_eq_div_mul]
    generalize n / 2^k = m
    simp
    split <;> omega

theorem mag_le (x : ℤ) : mag x ≤ x.natAbs := by cases x <;> simp [mag]

theorem fit_width (x : ℤ) : x.natAbs ≤ 2 ^ width x := by
  have h := Nat.lt_size_self (mag x)
  unfold width
  cases x <;> simp [mag] at * <;> omega

theorem width_of_lt {z : ℤ} {n : ℕ} (h : z.natAbs < 2^n) : width z ≤ n :=
  Nat.size_le.mpr ((mag_le z).trans_lt h)

theorem width_add (a b : ℤ) : width (a+b) ≤ width a + width b + 2 := by
  have u := (fit_width a).trans (Nat.pow_le_pow_right (by decide)
    (Nat.le_add_right (width a) (width b)))
  have v := (fit_width b).trans (Nat.pow_le_pow_right (by decide)
    (Nat.le_add_left (width b) (width a)))
  apply width_of_lt
  rw [pow_add _ _ 2]
  have := Int.natAbs_add_le a b
  have : 0 < 2^(width a+width b) := by positivity
  omega

theorem width_mul (a b : ℤ) : width (a*b) ≤ width a + width b + 1 := by
  have u := Nat.mul_le_mul (fit_width a) (fit_width b)
  apply width_of_lt
  rw [Int.natAbs_mul,pow_succ,pow_add]
  have : 0 < 2^width a * 2^width b := by positivity
  exact u.trans_lt (by omega)

theorem record_attach (x : ℤ) (b : Bool) :
    register (attach x b) =
      (side x, (2*mag x + (if b != side x then 1 else 0)).bits) := by
  cases x with
  | ofNat n =>
    cases b
    · have eq : attach (Int.ofNat n) false = Int.ofNat (2*n) := by simp [attach]
      rw [eq]
      rfl
    · have eq : attach (Int.ofNat n) true = Int.ofNat (2*n+1) := by simp [attach]
      rw [eq]
      rfl
  | negSucc n =>
    cases b
    · have eq : attach (Int.negSucc n) false = Int.negSucc (2*n+1) := by simp [attach]; omega
      rw [eq]
      rfl
    · have eq : attach (Int.negSucc n) true = Int.negSucc (2*n) := by simp [attach]; omega
      rw [eq]
      rfl

end Binary
open Binary

instance : Code ℤ := ⟨fun x => put (register x), fun _ _ h => reg_inj (Code.inj h)⟩

theorem int_length (x : ℤ) : (put x).length = 6+3*width x+1 := by
  change (put (register x)).length = _
  rw [pair_length]
  change 6*1 + 3*(mag x).bits.length + 1 = _
  rw [Nat.size_eq_bits_len]
  rfl

end Knowing.Fast
