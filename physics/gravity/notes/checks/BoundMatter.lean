import Mathlib.Basic.Real.Basic
import Mathlib.Tactic.FieldSimp
import Mathlib.Tactic.Linarith
import Mathlib.Tactic.LinearCombination
import Mathlib.Tactic.Ring

/-! Algebra of a supported sphere. These results take the equilibrium
and field equations as hypotheses. No equation of state is inferred. -/

set_option autoImplicit false
noncomputable section
namespace BoundMatter

/-- Divide all masses by the common surface area. -/
theorem wall (r ρ p σ τ : ℝ) (balance : 2*τ = p*r) :
    σ - 2*τ + (ρ+3*p)*r/3 = σ + ρ*r/3 := by
  rw [balance]
  ring

/-- The local pressure term and the two geometric factors cancel
pointwise for the constant density solution. -/
theorem uniform (s f ρ p : ℝ) (support : (3*s-f)*p = (f-s)*ρ) :
    (3*s-f)/2*(ρ+3*p) = f*ρ := by
  linear_combination (3/2)*support

/-- Differentiate the flux A*(m+k*r^3*p)/f using the three
equilibrium equations and f^2 = 1-2*m/r. Here k = 4*pi*chi. -/
theorem flux (r m A f ρ p k : ℝ) (hr : r ≠ 0) (hf : f ≠ 0) :
    let q := m+k*r^3*p
    let dA := A*q/(r^2*f^2)
    let dm := k*r^2*ρ
    let dp := -(ρ+p)*q/(r^2*f^2)
    let df := (m/r^2-dm/r)/f
    (dA*q+A*(dm+k*(3*r^2*p+r^3*dp)))/f-A*q*df/f^2 =
      k*r^2*A*(ρ+3*p)/f := by
  dsimp
  field_simp
  ring

/-- Every mass element contributes at least its own local compactness
times its exterior mass increment to the excess proper integral. -/
theorem excess (x f : ℝ) (positive : 0 < f)
    (radius : f^2 = 1-2*x) : x ≤ 1/f - 1 := by
  rw [le_sub_iff_add_le, le_div_iff₀ positive]
  have t : 0 ≤ (1-f)^2*(f+2) := mul_nonneg (sq_nonneg _) (by linarith)
  nlinarith [congrArg (fun a : ℝ => a*f) radius]

end BoundMatter
