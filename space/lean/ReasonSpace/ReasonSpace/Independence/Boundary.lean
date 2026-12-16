import ReasonSpace.Independence.Three

/-! Separation and the convention for bits outside the domain. -/
noncomputable section
namespace ReasonSpace.Paper.Independence
open Rule

/-- Answer every permissible question with a tie. -/
theorem separation_independent : OmitsOnly (Ask (I := Label)) separation := by
  have same (x y : Point) : SameAnswers Ask x y := by
    refine ⟨?_,?_,?_⟩ <;> intro a b h k <;> exact iff_of_true h k
  intro j
  cases j <;> simp only [ne_eq,reduceCtorEq,not_false_eq_true,iff_true,not_true_eq_false,iff_false]
  · exact fun h => h
  · exact fun g => Or.inl g
  · exact fun _ _ g => g
  · exact fun _ h _ g => ⟨g,fun t => (t h.rev).elim⟩
  · exact fun h => h (by decide) (i := 0) (j := 1) (by decide) (same _ _)
  · exact fun h => h
  · exact fun _ d => (d (same _ _)).elim
  · exact fun h t => (t h.rev).elim

/-- Change only the forbidden triple with three identical participants. -/
def extra (s : Laws Label) : Relation := fun p x y => s.r p x y ∨ (p = x ∧ x = y)

theorem extra_on_questions (s : Laws Label) {p x y : Point} (h : Ask p x y) :
    extra s p x y ↔ s.r p x y :=
  ⟨fun k => k.resolve_right (fun e => h.px e.1),Or.inl⟩

theorem domain_independent (s : Laws Label) : OmitsOnly (extra s) domain := by
  intro j
  cases j <;> simp only [ne_eq,reduceCtorEq,not_false_eq_true,iff_true,not_true_eq_false,iff_false]
  · intro h
    exact (h (p := O) (x := O) (y := O) (Or.inr ⟨rfl,rfl⟩)).px rfl
  · exact fun h => (s.total h).imp Or.inl Or.inl
  · intro p x y z a b h
    exact Or.inl (s.trans (a.resolve_right (fun e => h.px e.1))
      (b.resolve_right (fun e => h.py (e.1.trans e.2))) h)
  · intro p q x y ne a b h
    have u := a.resolve_right (fun e => h.xy e.2)
    have v := b.resolve_right (fun e => h.xy e.2)
    obtain ⟨k,l⟩ := s.agreement ne u v h
    exact ⟨Or.inl k,fun t g => l (fun e => t (.inl e)) ((extra_on_questions s h.rev).mp g)⟩
  · intro n i k ne h
    apply s.separation n ne
    refine ⟨?_,?_,?_⟩ <;> intro x y a b <;>
      rw [← extra_on_questions s a,← extra_on_questions s b]
    · exact h.1 _ _ a b
    · exact h.2.1 _ _ a b
    exact h.2.2 _ _ a b
  · exact fun h => Or.inl (s.balance h)
  · intro x y h d k
    apply s.closer h _ ((extra_on_questions s h.rev).mp k)
    intro g
    apply d
    refine ⟨?_,?_,?_⟩ <;> intro u v a b <;> rw [extra_on_questions s a,extra_on_questions s b]
    · exact g.1 _ _ a b
    · exact g.2.1 _ _ a b
    exact g.2.2 _ _ a b
  · intro p x y h k
    obtain ⟨n,t,g,e⟩ := s.stable h (fun z => k (.inl z))
    exact ⟨n,t,g,fun z => e ((extra_on_questions s g.rev).mp z)⟩

end ReasonSpace.Paper.Independence
