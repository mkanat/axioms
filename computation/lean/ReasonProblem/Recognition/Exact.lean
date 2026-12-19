import ReasonProblem.Recognition.Together

/-! Characterization for arbitrary promises, including all lawful
systems on a given stock and all completions of a record. -/
namespace ReasonProblem.Recognition
open ReasonSpace.Paper Completions Possibility Decision FiniteRecord
noncomputable section
variable {J : Type} [Fintype J] {C : Laws J → Prop} {P : ℕ → Laws J → Prop}

theorem recognition (q : Question J) : Recognized C P ↔ Listed C P := by
  constructor
  · rintro ⟨S,_,r,start,p,k,g⟩
    exact ⟨_,specified q r start true p k,fun n s t =>
      (g n s t).trans (transcript q r start true s n)⟩
  rintro ⟨a,w,l⟩
  let f : Row → Bool := fun _ => true
  refine ⟨Cell,inferInstance,scan a f,begin,w.program (Computable.const true),begin_ok,
    fun n s t => (l n s t).trans ?_⟩
  constructor
  · rintro ⟨k,h⟩
    obtain ⟨b,g⟩ := terminates (out := f) h
    obtain ⟨j,_,e⟩ := correct g
    change b = true at e
    exact e ▸ g
  intro g
  obtain ⟨k,h,_⟩ := correct g
  exact ⟨k,h⟩

theorem decision (q : Question J) : Decided C P ↔ Listed C P ∧ Listed C (fun n s => ¬P n s) := by
  constructor
  · rintro ⟨S,_,r,start,p,k,g⟩
    refine ⟨⟨_,specified q r start true p k,fun n s t => ?_⟩,
      ⟨_,specified q r start false p k,fun n s t => ?_⟩⟩
    · rw [← transcript]
      obtain ⟨⟨b,h⟩,e⟩ := g n s t
      exact ⟨fun a => (e b h).mpr a ▸ h,fun z => (e _ z).mp rfl⟩
    rw [← transcript]
    obtain ⟨⟨b,h⟩,e⟩ := g n s t
    exact ⟨fun a => Bool.eq_false_iff.mpr (mt (e b h).mp a) ▸ h,
      fun z x => Bool.false_ne_true ((e _ z).mpr x)⟩
  rintro ⟨⟨a,u,g⟩,⟨b,v,f⟩⟩
  refine ⟨Cell,inferInstance,scan (merge a b) side,begin,(u.merge_ok v).program side_ok,
    begin_ok,fun n s t => ⟨?_,?_⟩⟩
  · have r : ∃ i, Pass (merge a b) s (n,i) := by
      by_cases z : P n s
      · obtain ⟨j,h⟩ := (g n s t).mp z
        exact one_row (j := j) a b true h
      obtain ⟨j,h⟩ := (f n s t).mp z
      exact one_row (j := j) a b false h
    exact terminates r.choose_spec
  intro y h
  obtain ⟨i,m,e⟩ := correct h
  rw [merged] at m
  rw [e]
  cases z : side (n,i) with
  | false =>
    rw [z] at m
    exact ⟨fun k => (Bool.false_ne_true k).elim,fun k =>
      ((f n s t).mpr ⟨_,m⟩ k).elim⟩
  | true =>
    rw [z] at m
    exact ⟨fun _ => (g n s t).mpr ⟨_,m⟩,fun _ => rfl⟩

theorem either_side (q : Question J) :
    Decided C P ↔ Recognized C P ∧ Recognized C (fun n s => ¬P n s) := by
  rw [decision q,recognition q,recognition q]

end
end ReasonProblem.Recognition
