import ReasonSpace.Consequences.Decisions.Certificates
import ReasonSpace.Consequences.Geometry.Triangle

/-! A drawing obtained from T1. Choosing a witness lets later conclusions refer
to lengths and ranks without requiring a drawing from the Observer. -/
noncomputable section
namespace ReasonSpace.Paper
universe u
variable {I : Type u} [Fintype I]

/-- A finite-dimensional inner product space with a drawing of all the answers. -/
structure Model (s : Laws I) where
  space : Type u
  group : NormedAddCommGroup space
  inner : InnerProductSpace ℝ space
  finite : FiniteDimensional ℝ space
  point : I → space
  represents : RepresentsAll point s

attribute [instance] Model.group Model.inner Model.finite

def Laws.model (s : Laws I) : Model s := Classical.choice (by
  obtain ⟨V,g,r,f,_,p,h⟩ := s.representation
  exact ⟨⟨V,g,r,f,p,h⟩⟩)

namespace Laws
variable (s : Laws I) {a b c d : I}
abbrev point := s.model.point
abbrev length (i j : I) := dist (s.point i) (s.point j)

theorem distances :
    (∀ i j, s.length i j = s.length j i) ∧
    (∀ i j, 0 < s.length i j ↔ i ≠ j) ∧
    (∀ i j k, s.length i k ≤ s.length i j + s.length j k) ∧
    (∀ i j k, i ≠ j → i ≠ k → j ≠ k →
      (s.length i k = s.length i j + s.length j k ↔ s.between i j k)) := by
  refine ⟨fun _ _ => dist_comm ..,fun _ _ => ?_,fun _ _ _ => dist_triangle ..,?_⟩
  · rw [length,dist_pos,s.model.represents.1.ne_iff]
  intro i j k ij ik jk
  rw [← not_iff_not,← s.model.represents.triangle ij ik jk]
  exact ⟨fun h => lt_of_le_of_ne (dist_triangle ..) h, fun h => h.ne⟩

theorem length_pos (i j : I) : 0 < s.length i j ↔ i ≠ j := s.distances.2.1 i j

theorem length_add_iff (i j k : I) (ij : i ≠ j) (ik : i ≠ k) (jk : j ≠ k) :
    s.length i k = s.length i j + s.length j k ↔ s.between i j k :=
  s.distances.2.2.2 i j k ij ik jk

theorem disjoint (ab : a ≠ b) (ac : a ≠ c) (ad : a ≠ d)
    (bd : b ≠ d) (cd : c ≠ d) :
    s.r (two a c) (two b c) (two a d) ↔ s.length a b ≤ s.length c d :=
  s.model.represents.disjoint ab ac ad bd cd

/-- The comparison law determines every ratio and the isometry class of
the normalized span. The other drawing is universally quantified here. -/
theorem shape (ab : a ≠ b) :
    ∀ {V : Type*} [NormedAddCommGroup V] [InnerProductSpace ℝ V] (p : I → V),
      RepresentsAll p s →
      (∀ i j, s.length i j / s.length a b = dist (p i) (p j) / dist (p a) (p b)) ∧
      ∃ T : spanOf (RepresentsAll.normalized s.point a b) ≃ₗᵢ[ℝ]
          spanOf (RepresentsAll.normalized p a b),
        ∀ i, T (generator (RepresentsAll.normalized s.point a b) i) =
          generator (RepresentsAll.normalized p a b) i := by
  intro V _ _ p h
  exact ⟨s.model.represents.ratio h ab,s.model.represents.rigid h ab⟩

theorem midpoint {x t y : W I} (q : Ask t x y) (k : Ask x t (pair x y)) :
    s.M x t y ↔ mark s.point t = _root_.midpoint ℝ (mark s.point x) (mark s.point y) :=
  s.model.represents.mid q k

theorem betweenness (ab : a ≠ b) (ac : a ≠ c) (bc : b ≠ c) :
    s.between a b c ↔ s.point b ∈ openSegment ℝ (s.point a) (s.point c) := by
  rw [s.model.represents.between ab ac bc]
  exact ⟨fun h => mem_openSegment_of_ne_left_right (s.model.represents.1.ne ab)
    (s.model.represents.1.ne bc.symm) h,fun h => openSegment_subset_segment ℝ _ _ h⟩

theorem common_line (ac : a ≠ c) :
    ∀ b, a ≠ b → b ≠ c → s.straight a b c →
      ∃! r : ℝ, AffineMap.lineMap (s.point a) (s.point c) r = s.point b :=
  fun _ ab bc => s.model.represents.linear ab ac bc

theorem indistinguishable (m : s.M (atom a) (atom b) (atom c)) :
    SameAnswers s.r (atom b) (two a c) := s.model.represents.indistinguishable m

end Laws

variable {V : Type*} [NormedAddCommGroup V] [InnerProductSpace ℝ V]
  {s : Laws I} {p : I → V} {a b : I}

/-- Translation and choice of unit preserve the entire language. -/
theorem RepresentsAll.normalize (h : RepresentsAll p s) (ab : a ≠ b) :
    RepresentsAll (RepresentsAll.normalized p a b) s := by
  let f (x : V) := (dist (p a) (p b))⁻¹ • (x-p a)
  have pos := dist_pos.mpr (h.1.ne ab)
  have scale (x y : V) : dist (f x) (f y) = dist x y / dist (p a) (p b) := by
    rw [dist_rescale (inv_nonneg.mpr pos.le),div_eq_inv_mul]
  have affine (x : W I) (k : Valid x) : mark (f ∘ p) x = f (mark p x) := by
    simp only [mark,Function.comp_apply,f,smul_comm (x _ : ℝ) (dist (p a) (p b))⁻¹,
      ← Finset.smul_sum,smul_sub,Finset.sum_sub_distrib,← Finset.sum_smul,k.mass,one_smul]
  change RepresentsAll (f ∘ p) s
  refine ⟨fun i j e => h.1 (sub_left_inj.mp (smul_right_injective V (inv_ne_zero pos.ne') e)),?_⟩
  rw [h.2]
  funext t x y
  apply propext
  unfold read Predict
  apply and_congr_right
  intro k
  rw [affine t k.subject,affine x k.first,affine y k.second,scale,scale,
    div_le_div_iff_of_pos_right pos]

abbrev Laws.atUnit (s : Laws I) (a b : I) := RepresentsAll.normalized s.point a b

theorem Laws.unitDrawing (s : Laws I) (ab : a ≠ b) :
    RepresentsAll (s.atUnit a b) s ∧ s.atUnit a b a = 0 ∧ ‖s.atUnit a b b‖ = 1 := by
  have o : s.atUnit a b a = 0 := by simp [atUnit,RepresentsAll.normalized]
  refine ⟨s.model.represents.normalize ab,o,?_⟩
  have e := RepresentsAll.unit_dist s.point a b a b
  change dist (s.atUnit a b a) (s.atUnit a b b) = _ at e
  rw [div_self ((s.length_pos a b).mpr ab).ne',o,dist_zero_left] at e
  exact e


/-- A change of origin and a nonzero common scale leave the span of
differences unchanged. -/
private theorem difference_span (h : RepresentsAll p s) (ab : a ≠ b) (o : I) :
    spanOf (RepresentsAll.normalized p a b) = spanOf (fun i => p i - p o) := by
  rw [spanOf,spanOf,Finsupp.range_linearCombination,Finsupp.range_linearCombination]
  have sub (x : I) (i j : I) :
      p i - p j ∈ Submodule.span ℝ (Set.range (fun k => p k - p x)) := by
    rw [← sub_sub_sub_cancel_right (p i) (p j) (p x)]
    exact Submodule.sub_mem _ (Submodule.subset_span ⟨i,rfl⟩) (Submodule.subset_span ⟨j,rfl⟩)
  apply le_antisymm <;> apply Submodule.span_le.mpr
  · rintro _ ⟨i,rfl⟩
    exact Submodule.smul_mem _ _ (sub o i a)
  rintro _ ⟨i,rfl⟩
  let M := Submodule.span ℝ (Set.range (RepresentsAll.normalized p a b))
  have g (j : I) : p j - p a ∈ M := by
    have u : RepresentsAll.normalized p a b j ∈ M := Submodule.subset_span ⟨j,rfl⟩
    simpa only [RepresentsAll.normalized,smul_inv_smul₀ (dist_pos.mpr (h.1.ne ab)).ne'] using
      M.smul_mem (dist (p a) (p b)) u
  simpa using M.sub_mem (g i) (g o)

omit [Fintype I] in
/-- The two ways of writing the span of the differences from o agree. The
difference at o itself is zero. -/
theorem spanOf_sub {U : Type*} [NormedAddCommGroup U] [InnerProductSpace ℝ U]
    (p : I → U) (o : I) :
    spanOf (fun i => p i - p o) =
      Submodule.span ℝ (Set.range (fun i : {j // j ≠ o} => p i - p o)) := by
  rw [spanOf,Finsupp.range_linearCombination]
  apply le_antisymm <;> apply Submodule.span_le.mpr
  · rintro _ ⟨i,rfl⟩
    by_cases e : i = o
    · subst i; simp
    exact Submodule.subset_span ⟨⟨i,e⟩,rfl⟩
  rintro _ ⟨i,rfl⟩
  exact Submodule.subset_span ⟨i,rfl⟩

omit [Fintype I] in
theorem vectorSpan_eq_spanOf {U : Type*} [NormedAddCommGroup U] [InnerProductSpace ℝ U]
    (p : I → U) (o : I) : vectorSpan ℝ (Set.range p) = spanOf (fun i => p i - p o) := by
  rw [vectorSpan_range_eq_span_range_vsub_right_ne ℝ p o, spanOf_sub]
  rfl

theorem Laws.dimension (s : Laws I) :
    ∀ {U : Type*} [NormedAddCommGroup U] [InnerProductSpace ℝ U] (p : I → U),
      RepresentsAll p s →
      Module.finrank ℝ (vectorSpan ℝ (Set.range s.point)) =
      Module.finrank ℝ (vectorSpan ℝ (Set.range p)) := by
  intro U _ _ q k
  rcases isEmpty_or_nonempty I with _ | ⟨⟨o⟩⟩
  · have e : vectorSpan ℝ (Set.range s.point) = ⊥ := by
      rw [Set.range_eq_empty, vectorSpan_empty]
    have f : vectorSpan ℝ (Set.range q) = ⊥ := by rw [Set.range_eq_empty, vectorSpan_empty]
    rw [e,f,finrank_bot,finrank_bot]
  rw [vectorSpan_eq_spanOf _ o,vectorSpan_eq_spanOf _ o]
  by_cases g : ∃ b, o ≠ b
  · obtain ⟨b,ob⟩ := g
    obtain ⟨T,_⟩ := (s.shape ob q k).2
    rw [← difference_span s.model.represents ob o,← difference_span k ob o]
    exact T.toLinearEquiv.finrank_eq
  push Not at g
  have z : (fun i => s.point i - s.point o) = 0 := funext fun i => by simp [← g i]
  have w : (fun i => q i - q o) = 0 := funext fun i => by simp [← g i]
  rw [z,w]
  unfold spanOf
  rw [Finsupp.linearCombination_zero I s.model.space ℝ,Finsupp.linearCombination_zero I U ℝ]
  rw [LinearMap.range_zero,LinearMap.range_zero]
  exact (Module.finrank_zero_of_subsingleton).trans (Module.finrank_zero_of_subsingleton).symm

theorem RepresentsAll.equal {c d : I} (h : RepresentsAll p s)
    (t : s.tie (atom d) (atom a) (atom c)) : dist (p d) (p a) = dist (p d) (p c) := by
  simpa only [mark_atom] using h.tie_of t

end ReasonSpace.Paper
