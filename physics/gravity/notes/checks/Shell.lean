import Mathlib.Basic.Real.Basic
import Mathlib.Algebra.BigOperators.Group.Finset.Basic
import Mathlib.Tactic.FieldSimp
import Mathlib.Tactic.Linarith
import Mathlib.Tactic.LinearCombination
import Mathlib.Tactic.Ring

/-! Four radii for one stationary spherical source. The dilation law below is
a physical hypothesis. We need it at just two pairs of endpoints, and never
have to divide a path into infinitesimal pieces. -/

set_option autoImplicit false

namespace Gravity.Shell

/-- Either route from r to 2s. The two premises are values of the same
dilation law for changes of the squared reading F. They are written with
cross products to make sense as tests on finite measurements. -/
theorem four_radii (F : ℝ → ℝ) (r s : ℝ)
    (twice : 2 * (F (2*s) - F (2*r)) = F s - F r)
    (stretch : s * (F (2*s) - F s) = r * (F (2*r) - F r)) :
    s * (F s - F r) = 2 * (F (2*r) - F r) * (s - r) := by
  linear_combination s * twice - 2 * stretch

/-- The absolute strength is a datum. The same calculation transfers both
the strength and the reference value from one radius to another. -/
theorem readings (F : ℝ → ℝ) (r s M : ℝ) (hr : r ≠ 0) (hs : s ≠ 0)
    (twice : 2 * (F (2*s) - F (2*r)) = F s - F r)
    (stretch : s * (F (2*s) - F s) = r * (F (2*r) - F r))
    (measured : r * (F (2*r) - F r) = M) :
    s * (F (2*s) - F s) = M ∧
    F s - F r = 2 * M * (1/r - 1/s) := by
  refine ⟨stretch.trans measured, ?_⟩
  rw [← measured]
  have h := four_radii F r s twice stretch
  field_simp
  linear_combination h

/-- Three supported mechanisms. The reference and the strength both
cancel, even if F is expressed in the squared units of another mechanism. -/
theorem three_readings (a b c X Y Z M : ℝ)
    (ha : a ≠ 0) (hb : b ≠ 0) (hc : c ≠ 0)
    (ab : Y - X = M * (1/a - 1/b)) (bc : Z - Y = M * (1/b - 1/c)) :
    a * (c - b) * (Y - X) = c * (b - a) * (Z - Y) := by
  rw [ab, bc]
  field_simp

/-- For the proposed exterior profile, smaller divisions add exactly
and rescaling the segment alone divides its effect by the scale. -/
theorem subdivide (a b c k M : ℝ) (hk : k ≠ 0) :
    let d := fun r s : ℝ => 2 * M * (1/r - 1/s)
    d a b + d b c = d a c ∧ k * d (k*a) (k*b) = d a b := by
  dsimp
  constructor
  · ring
  · simp only [div_mul_eq_div_div]
    field_simp

/-- Complete the square in the local falling description. The diagonal
comparison changes the radial and the stationary terms together. -/
theorem falling_comparison (t x y v : ℝ) (hv : 1 - v^2 ≠ 0) :
    t^2 - (x + v*t)^2 - y^2 =
      (1 - v^2) * (t - v*x/(1 - v^2))^2 - x^2/(1 - v^2) - y^2 := by
  field_simp
  ring

/-- No change of the time ruler. The same increment h fits one
more or one less radial displacement, as viewed in the falling frame. -/
theorem radial_flash (t v d : ℝ) (hd : d^2 = 1) :
    t^2 - ((d - v)*t + v*t)^2 = 0 := by
  linear_combination -t^2 * hd

/-- One component of the second difference of squared distance. Here
v,w are the two successive step velocities and w - v = h a. -/
theorem second_difference (x v w a h : ℝ) (step : w - v = h * a) :
    (x + h*w)^2 - 2*x^2 + (x - h*v)^2 =
      h^2 * (w^2 + v^2 + 2*x*a) := by
  linear_combination 2 * h * x * step

/-- After summing components, D is the second difference divided by
h², K the mean kinetic energy and P the radial pull times the radius.
U denotes the ideal inverse-radius term. -/
theorem height_and_speed (D K P E U : ℝ)
    (orbit : D = 4*K - 2*P) (energy : E = K - U) :
    U = D/2 - 2*E - (U-P) ∧
    K + U = D - 3*E - 2*(U-P) := by
  constructor <;> linarith only [orbit, energy]

/-- The error in using the mean of the two adjacent edge energies is
a second difference of the potential. -/
theorem edge_energy (K₀ K₁ U₀ U U₁ : ℝ) :
    let e₀ := K₀ - (U₀ + U)/2
    let e₁ := K₁ - (U + U₁)/2
    (K₀+K₁)/2 - U = (e₀+e₁)/2 + (U₀+U₁-2*U)/4 := by
  dsimp
  ring

/-- The finite sum through N consecutive marks uses just two end
differences. x is the squared distance. -/
theorem two_ends (x : ℕ → ℝ) (N : ℕ) :
    (∑ i ∈ Finset.range N, (x (i+2) - 2*x (i+1) + x i)) =
      (x (N+1) - x N) - (x 1 - x 0) := by
  induction N with
  | zero => simp
  | succ n ih =>
    rw [Finset.sum_range_succ, ih]
    ring

end Gravity.Shell
