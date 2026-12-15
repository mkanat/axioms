import RelationalCrypto.Models.AnchorSensitivity
import Mathlib.Analysis.InnerProductSpace.NormDet

/-! Local principal stretches and the distinct finite-scale recovery criterion in §6.1. -/
open RelationalSpace

namespace RelationalCrypto.AngularSwing
open Real Intersections
open scoped RealInnerProductSpace
noncomputable section

/-- A flat chart uses orthogonal coordinate vectors. Equal radii give both
components the same length unit. -/
def chartRound (i j : Fin 2) (k : DiskAnchor) (x : EPlane) : EPlane :=
  x + shift k.radius k.phase (x j) • EuclideanSpace.single i 1

theorem chartRound_derivative {i j : Fin 2} (different : i ≠ j) (k : DiskAnchor) (x : EPlane) :
    ∃ A : EPlane →L[ℝ] EPlane, HasFDerivAt (chartRound i j k) A x ∧ A.toLinearMap.det = 1 := by
  obtain ⟨d,hd,_⟩ := shift_derivative k.nonneg k.interior k.phase (x j)
  let proj : EPlane →L[ℝ] ℝ := EuclideanSpace.proj j
  let e : EPlane := EuclideanSpace.single i 1
  let scalar := hd.hasFDerivAt.comp x proj.hasFDerivAt
  let A := ContinuousLinearMap.id ℝ EPlane + ((d • proj).smulRight e)
  have deriv : HasFDerivAt (chartRound i j k) A x := by
    have deriv := (hasFDerivAt_id x).add (scalar.smul_const e)
    apply deriv.congr_fderiv
    ext y n
    simp [A,ContinuousLinearMap.smulRight_apply,proj,mul_comm]

  refine ⟨A,deriv,?_⟩
  rw [← LinearMap.det_toMatrix (EuclideanSpace.basisFun (Fin 2) ℝ).toBasis,Matrix.det_fin_two]
  fin_cases i <;> fin_cases j <;> first | contradiction | norm_num [LinearMap.toMatrix_apply,A,proj,e,
    EuclideanSpace.basisFun_apply,EuclideanSpace.basisFun_repr,PiLp.single_apply,EuclideanSpace.proj,
    PiLp.proj,OrthonormalBasis.coe_toBasis_repr_apply,Pi.single_apply]

def chartChain (rounds : List (Bool × DiskAnchor)) (x : EPlane) :=
  rounds.foldl (fun p r => if r.1 then chartRound 1 0 r.2 p else chartRound 0 1 r.2 p) x

theorem chartChain_derivative (rounds : List (Bool × DiskAnchor)) (x : EPlane) :
    ∃ A : EPlane →L[ℝ] EPlane, HasFDerivAt (chartChain rounds) A x ∧ A.toLinearMap.det = 1 := by
  induction rounds generalizing x with
  | nil => exact ⟨_,hasFDerivAt_id x,LinearMap.det_id⟩
  | cons r rs ih =>
    obtain ⟨flag,k⟩ := r
    have step (i j : Fin 2) (ne : i ≠ j) :
        ∃ A : EPlane →L[ℝ] EPlane, HasFDerivAt (chartChain rs ∘ chartRound i j k) A x ∧ A.toLinearMap.det = 1 := by
      obtain ⟨A,hA,da⟩ := chartRound_derivative ne k x
      obtain ⟨B,hB,db⟩ := ih (chartRound i j k x)
      exact ⟨_,hB.comp x hA,by change (B.toLinearMap.comp A.toLinearMap).det = 1; simp [LinearMap.det_comp,da,db]⟩
    cases flag
    · exact step 0 1 (by decide)
    · exact step 1 0 (by decide)

theorem singular_product (A : EPlane →ₗ[ℝ] EPlane) (area : |A.det| = 1) :
    A.singularValues 0 * A.singularValues 1 = 1 := by
  have h := A.normDet_eq_prod_singularValues
  rw [A.normDet_eq_abs_det,area] at h
  simpa [finrank_euclideanSpace_fin,Finset.prod_range_succ] using h.symm

def principal (A : EPlane →ₗ[ℝ] EPlane) :=
  A.isSymmetric_adjoint_comp_self.eigenvectorBasis (finrank_euclideanSpace_fin (𝕜 := ℝ) : Module.finrank ℝ EPlane = 2)

set_option maxRecDepth 1024 in
theorem principal_norm (A : EPlane →ₗ[ℝ] EPlane) (i : Fin 2) :
    ‖A (principal A i)‖ = A.singularValues i := by
  let dim : Module.finrank ℝ EPlane = 2 := finrank_euclideanSpace_fin
  have eigen := A.isSymmetric_adjoint_comp_self.apply_eigenvectorBasis dim i
  have unit := (principal A).orthonormal.norm_eq_one i
  apply (sq_eq_sq₀ (norm_nonneg _) (A.singularValues_nonneg _)).mp
  rw [A.sq_singularValues_fin dim i,← real_inner_self_eq_norm_sq,← A.adjoint_inner_right]
  change ⟪principal A i, (A.adjoint.comp A) (principal A i)⟫ = _
  change (A.adjoint.comp A) (principal A i) = _ • principal A i at eigen
  rw [eigen,real_inner_smul_right,real_inner_self_eq_norm_sq,unit]
  simp

theorem reciprocal_stretch (A B : EPlane →ₗ[ℝ] EPlane) (area : |A.det| = 1)
    (inverse : Function.LeftInverse B A) (expands : 1 < A.singularValues 0) :
    let v := principal A (1 : Fin 2)
    ‖A v‖ = (A.singularValues 0)⁻¹ ∧ ‖A v‖ < 1 ∧ ‖B (A v)‖ = A.singularValues 0 * ‖A v‖ := by
  intro v
  have prod := singular_product A area
  have small : ‖A v‖ = (A.singularValues 0)⁻¹ := by
    rw [principal_norm]; exact (eq_inv_of_mul_eq_one_left (by simpa [mul_comm] using prod))
  refine ⟨small,small ▸ inv_lt_one_of_one_lt₀ expands,?_⟩
  rw [inverse,show ‖v‖ = 1 from (principal A).orthonormal.norm_eq_one _,principal_norm]
  exact prod.symm

/-- Subtract the very same shift, retaining the driving coordinate. -/
def chartUndo (i j : Fin 2) (k : DiskAnchor) (x : EPlane) : EPlane :=
  x - shift k.radius k.phase (x j) • EuclideanSpace.single i 1

theorem chartUndo_round {i j : Fin 2} (ne : i ≠ j) (k : DiskAnchor) (x : EPlane) :
    chartUndo i j k (chartRound i j k x) = x := by
  simp [chartUndo,chartRound,ne.symm]

def undoChain (rounds : List (Bool × DiskAnchor)) (x : EPlane) :=
  rounds.foldr (fun r p => if r.1 then chartUndo 1 0 r.2 p else chartUndo 0 1 r.2 p) x

theorem undo_leftInverse (rounds : List (Bool × DiskAnchor)) : Function.LeftInverse (undoChain rounds) (chartChain rounds) := by
  intro x
  induction rounds generalizing x with
  | nil => rfl
  | cons r rs ih =>
    obtain ⟨flag,k⟩ := r
    cases flag
    · exact (congrArg (chartUndo 0 1 k) (ih (chartRound 0 1 k x))).trans
        (chartUndo_round (i := 0) (j := 1) (by decide) k x)
    · exact (congrArg (chartUndo 1 0 k) (ih (chartRound 1 0 k x))).trans
        (chartUndo_round (i := 1) (j := 0) (by decide) k x)

theorem undo_differentiable (rounds : List (Bool × DiskAnchor)) : Differentiable ℝ (undoChain rounds) := by
  have one (i j : Fin 2) (k : DiskAnchor) : Differentiable ℝ (chartUndo i j k) := by
    have h : Differentiable ℝ (shift k.radius k.phase) := fun t => (shift_derivative k.nonneg k.interior _ t).choose_spec.1.differentiableAt
    exact differentiable_id.sub ((h.comp (EuclideanSpace.proj (𝕜 := ℝ) (ι := Fin 2) j).differentiable).smul_const _)
  induction rounds with
  | nil => exact differentiable_id
  | cons r rs ih =>
    obtain ⟨flag,k⟩ := r
    cases flag
    · exact (one 0 1 k).comp ih
    · exact (one 1 0 k).comp ih

/-- Apply the reciprocal law to the actual derivatives of a chord-swing chain
and its inverse at the corresponding ciphertext. -/
theorem chain_principal_stretch (rounds : List (Bool × DiskAnchor)) (x : EPlane) :
    let A := (fderiv ℝ (chartChain rounds) x).toLinearMap
    let B := (fderiv ℝ (undoChain rounds) (chartChain rounds x)).toLinearMap
    let v := principal A (1 : Fin 2)
    1 < A.singularValues 0 →
      ‖A v‖ = (A.singularValues 0)⁻¹ ∧ ‖A v‖ < 1 ∧ ‖B (A v)‖ = A.singularValues 0 * ‖A v‖ := by
  obtain ⟨A,hA,det⟩ := chartChain_derivative rounds x
  dsimp only
  rw [hA.fderiv]
  apply reciprocal_stretch _ _ (by rw [det,abs_one])
  let f := chartChain rounds
  let g := undoChain rounds
  have composite := ((undo_differentiable rounds (f x)).hasFDerivAt).comp x hA
  have identity : g ∘ f = id := funext (undo_leftInverse rounds)
  rw [identity] at composite
  have eq := composite.unique (hasFDerivAt_id x)
  exact fun y => DFunLike.congr_fun eq y

/-- The finite-scale example in §6.1. Integer frequencies descend to the
circle, and undoing the shear changes only the second coordinate. -/
def ripple (n : ℕ) (p : Torus) : Torus :=
  (p.1,p.2-((Angle.sin (n^2 • p.1)/(n:ℝ) : ℝ) : Angle))

theorem ripple_moves (n : ℕ) (p : Torus) : dist (ripple n p) p ≤ 1/(n:ℝ) := by
  rw [Prod.dist_eq,max_le_iff]
  constructor
  · change dist p.1 p.1 ≤ _; simp
  · change dist (p.2-_) p.2 ≤ _
    rw [dist_eq_norm,sub_sub_cancel_left,norm_neg]
    have le := coe_dist_le (Angle.sin (n^2 • p.1)/(n:ℝ)) 0
    simp only [Angle.coe_zero,dist_zero_right,sub_zero,abs_div,abs_of_nonneg (Nat.cast_nonneg n : (0:ℝ) ≤ n)] at le
    have unit : |Angle.sin (n^2 • p.1)| ≤ 1 := by rw [← Angle.sin_toReal]; exact abs_le.mpr ⟨neg_one_le_sin _,sin_le_one _⟩
    exact le.trans (div_le_div_of_nonneg_right unit (Nat.cast_nonneg _))

theorem ripple_recovery (n : ℕ) (p q : Torus) :
    dist (ripple n p) (ripple n q) ≤ dist p q + 2/(n:ℝ) := by
  have tri := dist_triangle (ripple n p) p (ripple n q)
  have tri' := dist_triangle p q (ripple n q)
  rw [dist_comm q (ripple n q)] at tri'
  have first := ripple_moves n p
  have second := ripple_moves n q
  simp only [div_eq_mul_inv] at first second ⊢
  linarith

theorem ripple_slope {n : ℕ} (pos : 0 < n) :
    HasDerivAt (fun t : ℝ => sin ((n:ℝ)^2*t)/(n:ℝ)) (n:ℝ) 0 := by
  have nz : (n:ℝ) ≠ 0 := by exact_mod_cast pos.ne'
  have h := ((hasDerivAt_sin ((n:ℝ)^2*0)).comp 0 ((hasDerivAt_id (0:ℝ)).const_mul ((n:ℝ)^2))).div_const (n:ℝ)
  simpa [Function.comp_def,pow_two,nz] using h

/-- The relations may be the observer's comparisons with the ciphertext budget
and plaintext tolerance, including their respective boundary conventions. -/
theorem recovery_fails_iff {S : Type*} (family : Set (Equiv.Perm S))
    (allowed recovered : S → S → Prop) :
    (¬ ∀ E ∈ family, ∀ m c, allowed c (E m) → recovered (E.symm c) m) ↔
    ∃ E ∈ family, ∃ m n, allowed (E n) (E m) ∧ ¬ recovered n m := by
  classical
  constructor
  · intro h
    push Not at h
    obtain ⟨E,hE,m,c,valid,bad⟩ := h
    exact ⟨E,hE,m,E.symm c,by simpa using valid,bad⟩
  · rintro ⟨E,hE,m,n,valid,bad⟩ good
    exact bad (by simpa using good E hE m (E n) valid)

end
end RelationalCrypto.AngularSwing
