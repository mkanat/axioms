import ReasonProblem.FiniteRecord.Walking

/-! No finite observation can force an uncomputable output sequence
for the reader, even away from the systems used in the existence proof. -/
namespace ReasonProblem.FiniteRecord
open ReasonSpace.Paper Classical Completions Possibility Decision
open Current Numbering Questions Written StabilitySearch Evidence
noncomputable section

variable {J : Type} [Fintype J]
def heard (s : Laws J) (q : Question J) : Entry J :=
  ⟨q.p,q.x,q.y,q.ok,decide (s.r q.p q.x q.y),decide (s.r q.p q.y q.x),by
    simpa using s.total q.ok⟩

theorem heard_iff (s t : Laws J) (q : Question J) :
    (heard s q).holds t.r ↔ answer s q = answer t q := by
  simp [heard,Entry.holds,answer,Prod.mk.injEq]

theorem nearby (s : Laws J) (qs : List (Question J)) :
    ∃ t, Agree answer qs s t ∧ Answerable t := by
  have ok : Fits s.r (qs.map (heard s)) := by
    intro a h
    obtain ⟨q,_,rfl⟩ := List.mem_map.mp h
    exact (heard_iff _ _ _).mpr rfl
  obtain ⟨t,g,c⟩ := completion _ ⟨s,ok⟩
  exact ⟨t,fun q h => (heard_iff _ _ _).mp (g _ (List.mem_map_of_mem h)),c⟩

theorem reader_failure {s : World} (h : Answerable s) (m : Mode) :
    ¬Sentences.CorrectOn m s := by
  have u : ComputablePred (fun n => decode s n = true) :=
    decide_via (Walking.actual_reader h) (fun _ => Iff.rfl)
  intro ok
  apply beyond_search m u.to_re
  intro k q
  simp only [Possibility.decode,standard.symm_apply_apply]
  exact ok q

theorem different {P : Replies} (h : ¬Computable P) (s : World) (qs : List (Question I)) :
    ∃ t, Agree answer qs s t ∧ decode t ≠ P := by
  obtain ⟨t,a,b⟩ := nearby s qs
  exact ⟨t,a,fun e => h (e ▸ Walking.actual_reader b)⟩

theorem any_record (l : List (Entry I)) (h : ∃ s : World, Fits s.r l) :
    ∃ t : World, Fits t.r l ∧ Computable (decode t) ∧ ∀ m, ¬Sentences.CorrectOn m t := by
  obtain ⟨t,a,b⟩ := completion l h
  exact ⟨t,a,Walking.actual_reader b,reader_failure b⟩

theorem no_local_truth (m : Mode) (s : World) :
    ¬Local answer (Sentences.CorrectOn m) s := by
  rintro ⟨qs,g⟩
  obtain ⟨t,h,a⟩ := nearby s qs
  exact reader_failure a m (g t h)

theorem possible_but_unforced (m : Mode) :
    (∃ s, Sentences.CorrectOn m s) ∧
    (∀ s : World, ¬Local answer (Sentences.CorrectOn m) s) := by
  obtain ⟨s,_,e⟩ := Sentences.possible m
  exact ⟨⟨s,e⟩,no_local_truth m⟩

end
end ReasonProblem.FiniteRecord
