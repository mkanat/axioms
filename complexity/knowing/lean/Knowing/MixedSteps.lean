import Mathlib.Algebra.Group.ForwardDiff
import Mathlib.Tactic.Ring

/-! # Mixed differences of a fixed integral polynomial -/

noncomputable section
namespace Knowing.Routing
open Finset
open scoped Classical

open Polynomial

def mixed (l : List ℕ) (f : ℤ → ℤ) : ℤ → ℤ :=
  match l with
  | [] => f
  | h :: t => fwdDiff (h:ℤ) (mixed t f)

theorem unit_step (l : List ℕ) (f : ℤ → ℤ) :
    fwdDiff 1 (mixed l f) = mixed l (fwdDiff 1 f) := by
  induction l with
  | nil => rfl
  | cons h t ih =>
    simp only [mixed,← ih]
    funext x
    simp only [fwdDiff]
    rw [add_right_comm x]
    ring

private theorem constant_step {f : ℤ → ℤ} {c : ℤ}
    (unit : ∀ x, fwdDiff 1 f x = c) (h : ℕ) (x : ℤ) :
    fwdDiff (h:ℤ) f x = c * h := by
  induction h with
  | zero => simp [fwdDiff]
  | succ h ih =>
    have u := unit (x+h)
    unfold fwdDiff at *
    rw [Nat.cast_succ,← add_assoc,← sub_add_sub_cancel _ (f (x+h)) _,u,ih]
    ring

theorem multiply_steps {f : ℤ → ℤ} {l : List ℕ} {c : ℤ}
    (top : ∀ x, ((fwdDiff (1:ℤ))^[l.length] f) x = c) (x : ℤ) :
    mixed l f x = c * (l.prod:ℤ) := by
  induction l generalizing f x with
  | nil => simpa [mixed] using top x
  | cons h t ih =>
    have unit (y) : fwdDiff 1 (mixed t f) y = c*(t.prod:ℤ) := by
      rw [unit_step]
      exact ih (by simpa only [List.length_cons,Function.iterate_succ_apply] using top) y
    rw [mixed,constant_step unit,List.prod_cons,Nat.cast_mul]
    ring

theorem full_difference (p : ℤ[X]) {l : List ℕ} (len : l.length = p.natDegree)
    (x : ℤ) : mixed l p.eval x =
      p.leadingCoeff * p.natDegree.factorial * (l.prod:ℤ) := by
  apply multiply_steps
  intro y
  rw [len,Polynomial.fwdDiff_iter_degree_eq_factorial]
  simp

/-- The intercept of the line and the choice of starting point drop out. -/
theorem mixed_affine (p : ℤ[X]) {l : List ℕ} (len : l.length+2 = p.natDegree)
    (t x : ℕ) (c : ℤ) :
    mixed (t::l) p.eval (c+x) - mixed (t::l) p.eval c =
      p.leadingCoeff * p.natDegree.factorial * (l.prod:ℤ) * t * x := by
  change mixed (x::t::l) p.eval c = _
  rw [full_difference p (by simpa using len)]
  simp only [List.prod_cons,Nat.cast_mul]
  ring

theorem mixed_ratio (p : ℤ[X]) {l : List ℕ} (len : l.length+2 = p.natDegree)
    (t h x : ℕ) (c d : ℤ) :
    mixed (h*t::l) p.eval (d+x) - mixed (h*t::l) p.eval d =
      h * (mixed (t::l) p.eval (c+x) - mixed (t::l) p.eval c) := by
  rw [mixed_affine p len,mixed_affine p len,Nat.cast_mul]
  ring

end Knowing.Routing
