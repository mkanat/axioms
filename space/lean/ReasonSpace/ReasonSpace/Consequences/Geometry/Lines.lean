import Mathlib.Analysis.Normed.Affine.Convex
import ReasonSpace.Consequences.Geometry.Straight
import Mathlib.LinearAlgebra.AffineSpace.FiniteDimensional

/-! §§32–37. Straightness and the dimensional step in a representation. -/
noncomputable section
namespace ReasonSpace.Paper
open scoped RealInnerProductSpace
variable {I V : Type*} [Fintype I] [NormedAddCommGroup V] [InnerProductSpace ℝ V]
  {s : Laws I} {p : I → V} {a b c d : I}

/-- The midpoint decisions are betweenness together with the tie at the middle label. -/
theorem Laws.midpoint_definition (s : Laws I) (ab : a ≠ b) (ac : a ≠ c) (bc : b ≠ c) :
    s.M (atom a) (atom b) (atom c) ↔
    s.between a b c ∧ s.tie (atom b) (atom a) (atom c) := by
  refine ⟨fun h => ⟨s.line ab ac bc h,h.1⟩,?_⟩
  obtain ⟨V,gr,ip,_,_,p,h⟩ := s.representation
  rw [h.midpoint_test ab ac bc,h.between ab ac bc,
    h.tie (ask_atoms ab.symm bc ac),mark_atom,mark_atom,mark_atom,
    dist_comm (p b) (p a),← eq_midpoint_iff_dist]
  rintro ⟨g,k⟩
  exact ⟨k,by linarith [dist_add_dist_of_mem_segment g]⟩

/-- Two labels that are both midpoints of the same pair are equal. -/
theorem Laws.unique (s : Laws I) (x : s.M (atom a) (atom b) (atom c))
    (y : s.M (atom a) (atom d) (atom c)) : b = d := by
  obtain ⟨V,gr,ip,_,_,p,h⟩ := s.representation
  apply h.1
  simpa only [mark_atom] using (h.mid_of x).trans
    (h.mid_of y).symm

/-- Three labels are on a line: one of them lies between the other two. -/
def Laws.straight (s : Laws I) (a b c : I) :=
  s.between a b c ∨ s.between b a c ∨ s.between a c b

/-- In every representation, three distinct labels are straight exactly when their
points are collinear. -/
theorem RepresentsAll.straight_iff (h : RepresentsAll p s)
    (ab : a ≠ b) (ac : a ≠ c) (bc : b ≠ c) :
    s.straight a b c ↔ Collinear ℝ {p a, p b, p c} := by
  rw [Laws.straight,h.between ab ac bc,h.between ab.symm bc ac,h.between ac ab bc.symm,
    mem_segment_iff_wbtw,mem_segment_iff_wbtw,mem_segment_iff_wbtw]
  constructor
  · rintro (k|k|k)
    · exact k.collinear
    · simpa [Set.insert_comm] using k.collinear
    · simpa [Set.pair_comm] using k.collinear
  · intro k
    rcases k.wbtw_or_wbtw_or_wbtw with k|k|k
    · exact .inl k
    · exact .inr (.inr k.symm)
    · exact .inr (.inl k.symm)

/-- On a straight triple, the middle point has a unique parameter on the line
through the other two. -/
theorem RepresentsAll.linear (h : RepresentsAll p s)
    (ab : a ≠ b) (ac : a ≠ c) (bc : b ≠ c) (l : s.straight a b c) :
    ∃! r : ℝ, AffineMap.lineMap (p a) (p c) r = p b := by
  rw [Laws.straight,h.between ab ac bc,h.between ab.symm bc ac,h.between ac ab bc.symm] at l
  have g : p b ∈ line[ℝ,p a,p c] := by
    rcases l with k|k|k
    · exact (mem_segment_iff_wbtw.mp k).mem_affineSpan
    all_goals
      exact (mem_segment_iff_wbtw.mp k).collinear.mem_affineSpan_of_mem_of_ne (by simp)
        (by simp) (by simp) (h.1.ne ac)
  obtain ⟨r,t⟩ := mem_affineSpan_pair_iff_exists_lineMap_eq.mp g
  exact ⟨r,t,fun _ e => AffineMap.lineMap_injective ℝ (h.1.ne ac) (e.trans t.symm)⟩

/-- A midpoint label cannot be told apart from the Collection of the ends. -/
theorem RepresentsAll.indistinguishable (h : RepresentsAll p s)
    (x : s.M (atom a) (atom b) (atom c)) :
    SameAnswers s.r (atom b) (two a c) := by
  rw [h.2]
  apply sameAnswers_of_mark_eq
  rw [two,mark_pair,h.mid_of x]

/-- The plane determined by the perpendicular point already has rank two.
The center and the opposite arm do not increase its rank. -/
theorem plane {x y : V} (u : ‖x‖ = 1) (v : ‖y‖ = 1)
    (tie : dist y (-x) = dist y x) :
    Module.finrank ℝ (Submodule.span ℝ ({0,-x,x,y} : Set V)) = 2 := by
  have k : ⟪y,x⟫ = 0 := by simpa using (neutral y 0 x).mp (by simpa)
  let f (b : Bool) := if b then x else y
  have orth : Orthonormal ℝ f := by
    rw [orthonormal_iff_ite]
    intro i j
    cases i <;> cases j <;> simp [f,u,v,k]
    rw [real_inner_comm,k]
  have e : Submodule.span ℝ ({0,-x,x,y} : Set V) = Submodule.span ℝ (Set.range f) := by
    have a : x ∈ Submodule.span ℝ (Set.range f) := Submodule.subset_span ⟨true,rfl⟩
    have b : y ∈ Submodule.span ℝ (Set.range f) := Submodule.subset_span ⟨false,rfl⟩
    apply le_antisymm <;> apply Submodule.span_le.mpr
    · rintro z hz
      simp only [Set.mem_insert_iff,Set.mem_singleton_iff] at hz
      rcases hz with rfl|rfl|rfl|rfl
      · exact Submodule.zero_mem _
      · exact Submodule.neg_mem _ a
      · exact a
      · exact b
    rintro _ ⟨(_|_),rfl⟩ <;> apply Submodule.subset_span <;> simp [f]
  rw [e,finrank_span_eq_card orth.linearIndependent,Fintype.card_bool]

end ReasonSpace.Paper
