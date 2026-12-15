import ReasonAlgorithm.Drawing

/-! At a tied input, every query along the run gives at most one
linear constraint. No creation is possible on this run. -/
noncomputable section
namespace ReasonAlgorithm
open scoped RealInnerProductSpace

variable {n : ℕ}

def base (n : ℕ) := axis (n := n) none

def Valid (u : Space n) := 0 < u none ∧ ‖u‖ = 1
theorem valid_base (n) : Valid (base n) := ⟨by simp [base,coord],unit⟩

theorem invisible (qs : List (Question n)) (small : qs.length < n) :
    ∃ u : Space n, Valid u ∧ (∃ i, favors u i) ∧
      ∀ q ∈ qs, q.gap u = q.gap (base n) := by
  let v : Option (Fin qs.length) → Space n
    | none => base n
    | some i => (qs.get i).vector
  let L : Space n →ₗ[ℝ] (Option (Fin qs.length) → ℝ) :=
    LinearMap.pi (fun i => (innerSL ℝ (v i)).toLinearMap)
  have nontrivial : ¬ Function.Injective L := by
    intro inj
    have h := LinearMap.finrank_le_finrank_of_injective inj
    simp [Space] at h
    omega
  rw [← LinearMap.ker_eq_bot,LinearMap.ker_eq_bot'] at nontrivial
  push Not at nontrivial
  obtain ⟨w,ker,ne⟩ := nontrivial
  have van (i) : ⟪v i,w⟫ = 0 := congrFun ker i
  have z : w none = 0 := by simpa [v,base,axis,EuclideanSpace.inner_single_left] using van none
  have nz : ∃ i : Fin n, w (some i) ≠ 0 := by
    by_contra! no
    apply ne
    ext i
    cases i
    · exact z
    · exact no _
  obtain ⟨i,hi⟩ := nz
  obtain ⟨d,dz,di,ds⟩ : ∃ d : Space n, d none = 0 ∧ 0 < d (some i) ∧
      ∀ j, ⟪v j,d⟫ = 0 := by
    rcases hi.lt_or_gt with neg|pos
    · exact ⟨-w,by simp [z],by simpa using neg,by simp [inner_neg_right,van]⟩
    · exact ⟨w,z,pos,van⟩
  let t := base n + d
  have tt : t none = 1 := by simp [t,base,coord,dz]
  have nt : t ≠ 0 := by intro e; simp [e] at tt
  have po : 0 < ‖t‖⁻¹ := inv_pos.mpr (norm_pos_iff.mpr nt)
  let u := ‖t‖⁻¹ • t
  have norm : ‖u‖ = 1 := norm_smul_inv_norm (𝕜 := ℝ) nt
  refine ⟨u,⟨by simpa [u,tt] using po,norm⟩,⟨i,(favors_iff _ _).mpr ?_⟩,?_⟩
  · simpa [u,t,base,coord] using mul_pos po di
  intro q m
  obtain ⟨j,rfl⟩ := List.mem_iff_get.mp m
  have s : ⟪(qs.get j).vector,d⟫ = 0 := ds (some j)
  have b : ⟪(qs.get j).vector,base n⟫ = 0 := by
    simp only [Question.vector,direction,inner_sub_left,real_inner_smul_left,base,orthogonal]
    ring
  rw [Question.affine _ _ norm]
  simp only [u,t,real_inner_smul_right,inner_add_right,b,s,add_zero,mul_zero]
  rfl

/-- Any correct strategy must certify that the required number of creations
is zero on this transcript, even if it could learn exact squared gaps. -/
theorem necessary (qs : List (Question n))
    (cert : ∀ u : Space n, Valid u → (∀ q ∈ qs, q.gap u = q.gap (base n)) →
      ∀ i, ¬ favors u i) : n ≤ qs.length := by
  by_contra! h
  obtain ⟨u,v,⟨i,p⟩,g⟩ := invisible qs h
  exact cert u v g i p

end ReasonAlgorithm
