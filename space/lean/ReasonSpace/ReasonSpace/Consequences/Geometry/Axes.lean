import ReasonSpace.Consequences.Geometry.Identities
import Mathlib.Analysis.InnerProductSpace.ProdL2

noncomputable section
namespace ReasonSpace
open scoped RealInnerProductSpace
variable {P V : Type*} [NormedAddCommGroup V] [InnerProductSpace ℝ V]

theorem norm_add_smul_sq {u x : V} (h : ⟪u,x⟫ = 0) (a : ℝ) :
    ‖x+a • u‖^2 = ‖x‖^2 + a^2 * ‖u‖^2 := by
  rw [norm_add_sq_real,real_inner_smul_right,real_inner_comm,h,norm_smul,Real.norm_eq_abs,
    mul_pow,sq_abs];ring

abbrev Plus (V : Type*) := WithLp 2 (V × ℝ)
def old (x : V) : Plus V := WithLp.toLp 2 (x,0)
def axis (b : V) (r : ℝ) : Plus V := WithLp.toLp 2 (b,r)

omit [InnerProductSpace ℝ V] in
theorem old_dist (x y : V) : dist (old x) (old y) = dist x y := by
  rw [WithLp.prod_dist_eq_of_L2]
  simp [old,Real.sqrt_sq dist_nonneg]

theorem adjoin (b : V) (r : ℝ) (hr : 0 < r) :
    dist (old b) (axis b r) = r ∧
    (∀ x, axis b r ≠ old x) ∧
    ∀ x, ⟪axis b r - old b,old x - old b⟫ = 0 := by
  refine ⟨?_,?_,?_⟩
  · rw [WithLp.prod_dist_eq_of_L2]
    simp [old,axis,Real.sqrt_sq hr.le,Real.norm_eq_abs,abs_of_pos hr]
  · intro x h
    exact hr.ne' (congrArg (fun z : Plus V => z.ofLp.2) h)
  · intro x
    simp [axis,old,WithLp.prod_inner_apply]

/-- The arbitrary finite sign pattern is obtained by choosing the
coordinates. Values -2, 0 and 2 avoid all endpoints at unit radius. -/
theorem orientation [Fintype P] {v : P → V} (h : Orthonormal ℝ v)
    (r : P → ℝ) (i : P) :
    let x := ∑ j, r j • v j
    dist x (-v i) ^ 2 - dist x (v i) ^ 2 = 4*r i := by
  have k := opposite (∑ j, r j • v j) 0 (v i)
  rw [sub_zero,real_inner_comm,h.inner_right_fintype] at k
  simpa using k

theorem grid_add (x y : V) : midpoint ℝ ((2:ℝ) • x) ((2:ℝ) • y) = x+y := by
  rw [midpoint_eq_smul_add,invOf_eq_inv]
  module

end ReasonSpace
