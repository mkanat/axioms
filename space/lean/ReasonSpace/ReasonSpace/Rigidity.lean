import ReasonSpace.Representation

noncomputable section
open scoped RealInnerProductSpace
namespace ReasonSpace
variable {E D V W : Type*} [LinearOrder D] [OrderBot D]
  [NormedAddCommGroup V] [InnerProductSpace ℝ V]
  [NormedAddCommGroup W] [InnerProductSpace ℝ W]

abbrev spanOf (v : E → V) := LinearMap.range (Finsupp.linearCombination ℝ v)

def generator (v : E → V) (x : E) : spanOf v :=
  ⟨v x, Finsupp.single x 1, by rw [Finsupp.linearCombination_single,one_smul]⟩

theorem gram_rigid (v : E → V) (w : E → W) (h : ∀ i j, ⟪v i,v j⟫ = ⟪w i,w j⟫) :
    ∃ T : (spanOf v) ≃ₗᵢ[ℝ] (spanOf w), ∀ x, T (generator v x) = generator w x := by
  let f := Finsupp.linearCombination ℝ v
  let g := Finsupp.linearCombination ℝ w
  have gram (a b : E →₀ ℝ) : ⟪f a,f b⟫ = ⟪g a,g b⟫ := by
    induction a using Finsupp.induction_linear with
    | zero => simp
    | add a c ha hc => rw [map_add,map_add,inner_add_left,inner_add_left,ha,hc]
    | single i r =>
      induction b using Finsupp.induction_linear with
      | zero => simp
      | add a c ha hc => rw [map_add,map_add,inner_add_right,inner_add_right,ha,hc]
      | single j s =>
        simp only [f,g,Finsupp.linearCombination_single,real_inner_smul_left,real_inner_smul_right,h]
  have eq (a : E →₀ ℝ) : ‖g a‖ = ‖f a‖ := by
    have t := gram a a
    rw [real_inner_self_eq_norm_sq,real_inner_self_eq_norm_sq] at t
    nlinarith [norm_nonneg (f a),norm_nonneg (g a)]
  choose lift hl using (show ∀ z : f.range, ∃ a, f a = z.val from fun z => z.property)
  have uniq (a b : E →₀ ℝ) (e : f a = f b) : g a = g b := by
    rw [← sub_eq_zero,← map_sub,← norm_eq_zero,eq,map_sub,e,sub_self,norm_zero]
  let L : f.range →ₗᵢ[ℝ] g.range :=
    { toFun := fun z => g.rangeRestrict (lift z)
      map_add' := by
        intro x y
        apply Subtype.ext
        change g _ = g _ + g _
        rw [← map_add]
        exact uniq _ _ (by rw [map_add,hl,hl,hl];rfl)
      map_smul' := by
        intro a x
        apply Subtype.ext
        change g _ = a • g _
        rw [← map_smul]
        exact uniq _ _ (by rw [map_smul,hl,hl];rfl)
      norm_map' := by intro z; change ‖g _‖ = ‖z.val‖;rw [eq,hl] }
  have sur : Function.Surjective L := by
    rintro ⟨z,a,rfl⟩
    exact ⟨f.rangeRestrict a,Subtype.ext (uniq _ a (hl _))⟩
  refine ⟨LinearIsometryEquiv.ofSurjective L sur,fun x => ?_⟩
  apply Subtype.ext
  change g (lift (generator v x)) = w x
  rw [uniq _ (Finsupp.single x 1) (by rw [hl];simp [f,generator])]
  simp [g]

namespace Realization
variable {s : System E D} (F : Realization s V) (H : Realization s W)

def normalized (a b i : E) := (dist (F.f a) (F.f b))⁻¹ • (F.f i - F.f a)

theorem normalized_dist (a b i j : E) :
    dist (F.normalized a b i) (F.normalized a b j) =
      dist (F.f i) (F.f j) / dist (F.f a) (F.f b) := by
  unfold normalized
  rw [dist_eq_norm,← smul_sub,sub_sub_sub_cancel_right,norm_smul,Real.norm_eq_abs,
    abs_of_nonneg (inv_nonneg.mpr dist_nonneg),dist_eq_norm (F.f i),div_eq_inv_mul]

theorem rigid {a b : E} (ne : a ≠ b) :
    ∃ T : (spanOf (F.normalized a b)) ≃ₗᵢ[ℝ] (spanOf (H.normalized a b)),
      ∀ x, T (generator (F.normalized a b) x) = generator (H.normalized a b) x := by
  apply gram_rigid
  have d (i j : E) : dist (F.normalized a b i) (F.normalized a b j) =
      dist (H.normalized a b i) (H.normalized a b j) := by
    rw [normalized_dist,normalized_dist,div_eq_div_iff (dist_pos.mpr (F.inj.ne ne)).ne'
      (dist_pos.mpr (H.inj.ne ne)).ne']
    exact F.proportional H i j a b
  have e (i : E) : ‖F.normalized a b i‖ = ‖H.normalized a b i‖ := by
    simpa [normalized] using d i a
  intro i j
  have k := congrArg (fun r : ℝ => r ^ 2) (d i j)
  simp only [dist_eq_norm,norm_sub_sq_real,e] at k
  linarith

end Realization
end ReasonSpace
