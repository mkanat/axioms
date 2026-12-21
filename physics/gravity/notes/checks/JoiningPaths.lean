import Mathlib.Basic.Real.Basic
import Mathlib.Tactic.Linarith
import Mathlib.Tactic.Ring

/-! Finite identities for comparing two matter paths. The physical
identification of an action with the accumulated phase is an input. -/

set_option autoImplicit false
namespace JoiningPaths

variable {A : Type*}

/-- If every triangle closes, a single label per path suffices.
An arbitrary reference path fixes the common offset. -/
theorem singleRecord (D : A → A → ℝ) (r : A)
    (h : ∀ a b c, D a c = D a b + D b c) :
    ∀ a b, D a b = D a r - D b r := by
  intro a b
  exact eq_sub_of_add_eq (h a b r).symm

theorem commonOffset (u v : A → ℝ) (r : A)
    (h : ∀ a b, u a - u b = v a - v b) :
    ∀ a, u a - v a = u r - v r := by
  intro a
  linarith [h a r]

def chain (u : ℕ → ℝ) : ℕ → ℝ
  | 0 => 0
  | n+1 => chain u n + (u n - u (n+1))

theorem subdivision (u : ℕ → ℝ) (n : ℕ) :
    chain u n = u 0 - u n := by
  induction n with
  | zero => simp [chain]
  | succ n ih => rw [chain, ih]; ring

/-- The error made by replacing each half by the endpoint average
is a second difference, with all directions fixed by subtraction. -/
theorem endpoint (d a b c : ℝ) :
    d*(a+c)/2 - ((d/2)*(a+b)/2 + (d/2)*(b+c)/2) =
      d*(a - 2*b + c)/4 := by ring

/-- The change of two adjacent kinetic steps under a shift of the
middle point, including the linear potential and laser terms. -/
theorem vertex (l x r e grad kick : ℝ) :
    ((x+e-l)^2+(r-(x+e))^2)/2 - ((x-l)^2+(r-x)^2)/2 -
      e*grad + e*kick = e*(2*x-l-r-grad+kick) + e^2 := by ring

theorem noLinearTerm (l x r grad kick : ℝ) (motion : r-2*x+l = kick-grad) :
    2*x-l-r-grad+kick = 0 := by linarith

/-- The exact identity for a cubic potential and its derivative. -/
theorem cubic (x y : ℝ) :
    (x^3-y^3) - (x-y)*(3*x^2+3*y^2)/2 = -(x-y)^3/2 := by ring

end JoiningPaths
