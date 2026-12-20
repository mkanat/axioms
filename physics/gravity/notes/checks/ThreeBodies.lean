import Mathlib.Basic.Real.Basic
import Mathlib.Tactic.Linarith
import Mathlib.Tactic.NormNum
import Mathlib.Tactic.Positivity
import Mathlib.Tactic.Ring

/-! Can a single mixture for each body keep the arithmetic center at rest?
The geometry and hypotheses about motion are in three_bodies.md. This file
checks the minimizing proportions and the incompatible balance equations. -/
set_option autoImplicit false
noncomputable section
namespace ThreeBodies

/-- Four times the squared distance to T in ruler units. The dot product of
the two spatial arms (before halving) is -d. -/
def cost (d t x y : ℝ) : ℝ := t^2 + 4*x^2 + 16*y^2 - 2*d*x*y

/-- These identities certify strict minima at the indicated weights.
In each identity the excess is a sum of squares. -/
theorem right {t x y : ℝ} (sum : t+x+y=1) :
    cost 0 t x y = 16/21 + (t-16/21)^2 + 4*(x-4/21)^2 + 16*(y-1/21)^2 := by
  unfold cost
  linarith

theorem obtuse {t x y : ℝ} (sum : t+x+y=1) :
    cost 4 t x y = 12/19 + (t-12/19)^2 + 4*(x-y-3/19)^2 + 12*(y-2/19)^2 := by
  unfold cost
  linarith

/-- At an outer vertex, z is the sum of the two body weights. The other
outer vertex gets weight y. Here a,b are the squared lengths 4,16 in
either order. -/
def outer (a b d z y : ℝ) : ℝ := (1-z)^2 + a*z^2 + b*y^2 + 2*d*z*y

theorem discard {a b d z y : ℝ} (hb : 0 < b) (hd : 0 ≤ d)
    (hz : 0 ≤ z) (hy : 0 < y) : outer a b d z 0 < outer a b d z y := by
  unfold outer
  have prod : 0 ≤ 2*d*z*y := by positivity
  have strict : 0 < b*y^2 := by positivity
  linarith

theorem outerB (d z : ℝ) :
    outer 4 16 d z 0 = 4/5 + 5*(z-1/5)^2 := by unfold outer; ring

theorem outerC (d z : ℝ) :
    outer 16 4 d z 0 = 16/17 + 17*(z-1/17)^2 := by unfold outer; ring

/-- A right angle forces inverse-square scaling for the pair response
if the two contributions are in the same proportion as the weights.
The common magnitude remains free. -/
theorem shape (f : ℝ → ℝ)
    (balance : ∀ r s : ℝ, 0 < r → 0 < s → r^2 * f r = s^2 * f s)
    {r : ℝ} (hr : 0 < r) : f r = f 1 / r^2 := by
  rw [eq_div_iff (by positivity)]
  simpa [mul_comm] using balance r 1 hr zero_lt_one

/-- g and h are the two unchanged outer contributions. The
multipliers m,n at the middle body can be chosen separately for each
drawing. In fact the two balance equations force all four values to zero. -/
theorem incompatible {g h m n : ℝ}
    (rightB : g = m*(4/21)) (rightC : h = m*(1/21))
    (obtuseB : g = n*(5/19)) (obtuseC : h = n*(2/19)) :
    g = 0 ∧ h = 0 ∧ m = 0 ∧ n = 0 := by
  constructor
  · linarith
  exact ⟨by linarith, by linarith, by linarith⟩

end ThreeBodies
