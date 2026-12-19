import ReasonSpace.Consequences.Constructions.Grid

/-! Increasing the rank, adding an axis, and creating the third of Appendix A. -/
noncomputable section
namespace ReasonSpace.Paper
open scoped RealInnerProductSpace
variable {I V D : Type*} [Fintype I] [NormedAddCommGroup V] [InnerProductSpace ℝ V]
  {s : Laws I} {p : I → V} {v : D → V}

/-- A nonzero vector equidistant from each unit vector and its negative raises the rank of an
orthonormal family by one. -/
theorem increase [Fintype D] (h : Orthonormal ℝ v) {x : V} (ne : x ≠ 0)
    (ties : ∀ i, dist x (-v i) = dist x (v i)) :
    Module.finrank ℝ (Submodule.span ℝ (Set.range
      (fun o : Option D => o.casesOn' x v))) = Fintype.card D + 1 := by
  rw [finrank_span_eq_card (h.linearIndependent.option (outside_span ne ties)),
    Fintype.card_option]

/-- Two fresh labels in succession: the first is at the unit distance `bu` from the center `b` and
ties the ends of every ruler through `b`, and the second is its reflection through `b`. -/
theorem Laws.adjoin_pair (s : Laws I) (b u : I) (bu : b ≠ u) :
    ∃ next : Laws (Option I), Extends s next ∧
      next.tie (atom (some b)) (atom none) (atom (some u)) ∧
      (∀ a c : I, a ≠ c → s.M (atom a) (atom b) (atom c) →
        next.tie (atom none) (atom (some a)) (atom (some c))) ∧
      ∃ last : Laws (Option (Option I)), Extends next last ∧
        last.M (atom none) (atom (some (some b))) (atom (some none)) := by
  obtain ⟨V,gr,ip,_,_,p,h⟩ := s.representation
  obtain ⟨e,ne,g⟩ := adjoin (p b) (dist (p b) (p u)) (dist_pos.mpr (h.1.ne bu))
  obtain ⟨next,k,l⟩ := h.enlarge.create
    (by rintro ⟨i,z⟩;exact ne (p i) z.symm)
  refine ⟨next,k,?_,?_,?opposite⟩
  case opposite =>
    let r := dist (p b) (p u)
    have pos : 0 < r := dist_pos.mpr (h.1.ne bu)
    let z := (2:ℝ) • old (p b) - axis (p b) r
    have fresh : z ∉ Set.range (System.insert (old ∘ p) (axis (p b) r)) := by
      rintro ⟨(_|i),eq⟩ <;>
        have t := congrArg (fun v : Plus V => v.ofLp.2) eq <;>
        simp [System.insert,z,old,axis,r,h.1.ne bu] at t
      unfold r at pos
      linarith
    obtain ⟨last,ext,rep⟩ := l.create fresh
    refine ⟨last,ext,?_⟩
    rw [rep.midpoint_test (by simp) (by simp) (by simp),midpoint_comm,extend_iff]
    rfl
  · rw [l.tie (ask_atoms (by simp) (by simp [bu]) (by simp))]
    simpa only [mark_atom,System.insert,Function.comp_apply,old_dist] using e
  intro a c ac m
  have mid := h.enlarge.mid_of m
  simp only [mark_atom,Function.comp_apply] at mid
  have a' : old (p b) - (old (p c) - old (p b)) = old (p a) := by
    rw [mid,midpoint_eq_smul_add,invOf_eq_inv];module
  have t := (neutral _ _ _).mpr (g (p c))
  rw [a',add_sub_cancel] at t
  rw [l.tie (ask_atoms (by simp) (by simp) (by simp [ac])),mark_atom,mark_atom,mark_atom]
  exact t

/-- One fresh label at the unit distance `bu` from the center `b` that ties the ends of every
ruler through `b`. -/
theorem Laws.enlarge_frame (s : Laws I) (b u : I) (bu : b ≠ u) :
    ∃ next : Laws (Option I), Extends s next ∧
      next.tie (atom (some b)) (atom none) (atom (some u)) ∧
      ∀ a c : I, a ≠ c → s.M (atom a) (atom b) (atom c) →
        next.tie (atom none) (atom (some a)) (atom (some c)) := by
  obtain ⟨t,h,k,g,_⟩ := s.adjoin_pair b u bu
  exact ⟨t,h,k,g⟩

/-- When the point one third of the way from `a` to `b` is unoccupied, a fresh label drawn there
has both decisions for a third. -/
theorem RepresentsAll.create_third (h : RepresentsAll p s) {a b : I} (ab : a ≠ b)
    (fresh : (1/3:ℝ) • ((2:ℝ) • p a + p b) ∉ Set.range p) :
    ∃ next : Laws (Option I), Extends s next ∧
      next.M (atom (some a)) (atom none) (two none (some b)) := by
  obtain ⟨next,k,l⟩ := h.create fresh
  exact ⟨next,k,(l.third (by simp) (by simp [ab]) (by simp)).mpr rfl⟩

end ReasonSpace.Paper
