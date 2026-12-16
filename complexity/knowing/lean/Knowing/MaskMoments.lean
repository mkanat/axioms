import Mathlib.Algebra.Order.BigOperators.Group.Finset
import Mathlib.Algebra.BigOperators.Ring.Finset
import Mathlib.Data.Fintype.Powerset
import Mathlib.Data.Finset.SymmDiff
import Mathlib.Tactic.Linarith
import Mathlib.Tactic.Ring
import Mathlib.Algebra.Order.Ring.Abs
import Mathlib.Tactic.Positivity

/-! # Fluctuations under uniformly chosen masks -/

noncomputable section
namespace Knowing.Deform
open Finset
open scoped Classical symmDiff

variable {V : Type} [Fintype V] [DecidableEq V]

def flip (s : Finset V) : Equiv.Perm (Finset V) where
  toFun x := x ∆ s
  invFun x := x ∆ s
  left_inv _ := symmDiff_symmDiff_cancel_right ..
  right_inv _ := symmDiff_symmDiff_cancel_right ..

def walk (s x : Finset V) : ℤ := ∑ i ∈ s, if i ∈ x then 1 else -1

omit [Fintype V] in
private theorem pair (s : Finset V) {i : V} (hi : i ∉ s) (x : Finset V) :
    walk (insert i s) x = walk s x + (if i ∈ x then 1 else -1) ∧
    walk (insert i s) (flip {i} x) = walk s x - (if i ∈ x then 1 else -1) := by
  have eq : walk s (flip {i} x) = walk s x := by
    apply sum_congr rfl
    intro k hk
    have ne : k ≠ i := by rintro rfl; contradiction
    simp [flip,mem_symmDiff,ne]
  have add (y : Finset V) :
      walk (insert i s) y = walk s y + (if i ∈ y then 1 else -1) := by
    rw [walk, sum_insert hi, add_comm, walk]
  rw [add,add,eq]
  by_cases hx : i ∈ x <;> simp [flip,mem_symmDiff,hx,sub_eq_add_neg]

def volume (V : Type) [Fintype V] : ℤ := 2^Fintype.card V

private theorem moments (s : Finset V) :
    (∑ x, (walk s x)^2) = volume V * s.card ∧
    (∑ x, (walk s x)^4) = volume V * (3*(s.card:ℤ)^2-2*s.card) := by
  induction s using Finset.induction_on with
  | empty => simp [walk]
  | @insert i s hi ih =>
    let w := walk (insert i s)
    have shift (n : ℕ) : ∑ x, (w (flip {i} x))^n = ∑ x, (w x)^n :=
      Equiv.sum_comp (flip {i}) (fun x => (w x)^n)
    have two (x) : (w x)^2 + (w (flip {i} x))^2 = 2*(walk s x)^2+2 := by
      rw [show w x = _ from (pair s hi x).1,show w (flip {i} x) = _ from (pair s hi x).2]
      split <;> ring
    have four (x) : (w x)^4 + (w (flip {i} x))^4 =
        2*(walk s x)^4+12*(walk s x)^2+2 := by
      rw [show w x = _ from (pair s hi x).1,show w (flip {i} x) = _ from (pair s hi x).2]
      split <;> ring
    have t := sum_congr (s₁ := univ) rfl (fun x _ => two x)
    have u := sum_congr (s₁ := univ) rfl (fun x _ => four x)
    simp only [sum_add_distrib,← mul_sum, shift, ih.1, ih.2, sum_const, card_univ,
      Fintype.card_finset, nsmul_eq_mul, Nat.cast_pow, Nat.cast_ofNat] at t u
    simp only [card_insert_of_notMem hi,Nat.cast_add,Nat.cast_one]
    unfold w volume at *
    constructor <;> linarith

/-- For A² ≥ 2d the expected absolute displacement on d positions is
at least d/(2A). Keep the proof integral and unnormalized. -/
theorem fluctuation (s : Finset V) (A : ℤ) (pos : 0 < A) (wide : 2*(s.card:ℤ) ≤ A^2) :
    volume V * s.card ≤ 2*A*∑ x, |walk s x| := by
  have point (z : ℤ) : 3*A^2*z^2 ≤ 2*A^3*|z| + z^4 := by
    have h : 0 ≤ |z| * (|z|-A)^2*(|z|+2*A) := by positivity
    have k : |z|^4 = z^4 := by rw [show 4 = 2*2 by decide,pow_mul,sq_abs,pow_mul]
    linarith [sq_abs z,congrArg (fun t => 3*A^2*t) (sq_abs z)]
  have h := sum_le_sum (s:=univ) fun x _ => point (walk s x)
  rw [sum_add_distrib,← mul_sum,← mul_sum,(moments s).1,(moments s).2] at h
  have cost : 3*(s.card:ℤ)^2 - 2*s.card ≤ 2*A^2*s.card := by
    nlinarith [mul_le_mul_of_nonneg_right wide (Int.natCast_nonneg s.card)]
  apply le_of_mul_le_mul_left _ (show 0 < A^2 by positivity)
  linarith [mul_le_mul_of_nonneg_left cost (show 0 ≤ volume V by unfold volume; positivity)]

end Knowing.Deform
