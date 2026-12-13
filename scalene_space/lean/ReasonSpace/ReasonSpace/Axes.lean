import ReasonSpace.Requests
import ReasonSpace.Converse
import Mathlib.Analysis.InnerProductSpace.ProdL2

noncomputable section
namespace ReasonSpace
open scoped RealInnerProductSpace
variable {P V : Type*} [NormedAddCommGroup V] [InnerProductSpace ℝ V]

theorem axis_test (u x : V) :
    dist 0 (midpoint ℝ u x) = dist (midpoint ℝ 0 u) (midpoint ℝ 0 x) ↔ ⟪u,x⟫ = 0 := by
  rw [midpoint_comm 0 u,midpoint_comm 0 x,mid_dist,dist_zero_left,midpoint_eq_smul_add,
    invOf_eq_inv,norm_smul,Real.norm_eq_abs,abs_of_pos (by norm_num : (0:ℝ) < 2⁻¹),
    dist_eq_norm]
  have a := norm_add_sq_real u x
  have b := norm_sub_sq_real u x
  constructor
  · intro e
    have eq : ‖u+x‖ = ‖u-x‖ := by linarith
    rw [eq] at a
    linarith
  · intro e
    have pos := norm_nonneg (u+x)
    have pos' := norm_nonneg (u-x)
    nlinarith

theorem axis_legal {u x : V} (hu : u ≠ 0) (hx : x ≠ 0) (orth : ⟪u,x⟫ = 0) :
    Legal 0 (midpoint ℝ u x) (midpoint ℝ 0 u) (midpoint ℝ 0 x) := by
  have ne : u ≠ x := by rintro rfl; exact hu (inner_self_eq_zero.mp orth)
  have d : dist 0 (midpoint ℝ u x) ≠ 0 := by
    rw [(axis_test ..).mpr orth,midpoint_comm 0 u,midpoint_comm 0 x,mid_dist]
    exact (half_pos (dist_pos.mpr ne)).ne'
  exact ⟨mt dist_eq_zero.mpr d,mt dist_eq_zero.mpr
    (by rwa [← (axis_test ..).mpr orth]),
    fun h => hu ((midpoint_eq_left_iff ℝ).mp h.1.symm).symm,
    fun h => hx ((midpoint_eq_left_iff ℝ).mp h.1.symm).symm⟩

theorem pythagoras {u x : V} (h : ⟪u,x⟫ = 0) (a : ℝ) :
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

theorem old_mean (x y : V) : midpoint ℝ (old x) (old y) = old (midpoint ℝ x y) := by
  simp [old,midpoint_eq_smul_add,← WithLp.toLp_add,← WithLp.toLp_smul]

theorem old_term (p : P → V) (t : Term P) :
    value (old ∘ p) t = old (value p t) := by
  induction t with
  | point => rfl
  | joint a b ha hb =>
    exact (congrArg₂ (midpoint ℝ) ha hb).trans (old_mean _ _)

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
