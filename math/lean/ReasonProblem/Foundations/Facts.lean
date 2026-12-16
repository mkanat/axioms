import ReasonProblem.Foundations.Records

/-! Extract an actual failed condition among finitely many supplied
tests. The index is a place in the list of facts. -/
namespace ReasonProblem.Answers
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

variable {I Y : Type}
theorem inspect (r : Roles I) (f : I → Bool) :
    (∀ i, f i = true) ∨ ∃ i, f i = false := by
  induction r with
  | empty => exact .inl fun i => Empty.elim i
  | more _ ih =>
    cases e : f none with
    | false => exact .inr ⟨none,e⟩
    | true =>
      rcases ih (fun i => f (some i)) with ok | ⟨i,h⟩
      · refine .inl ?_
        intro i
        cases i with
        | none => exact e
        | some i => exact ok i
      exact .inr ⟨some i,h⟩

theorem must_differ (r : Roles I) (p : Y → Prop) (f : Y → I → Bool) :
    (¬∃ y, p y ∧ ∀ i, f y i = true) ↔ ∀ y, p y → ∃ i, f y i = false := by
  constructor
  · intro h y e
    exact (inspect r (f y)).resolve_left fun good => h ⟨y,e,good⟩
  rintro h ⟨y,e,good⟩
  obtain ⟨i,k⟩ := h y e
  exact Bool.false_ne_true (k.symm.trans (good i))

/-- Graph of an answer for a fixed request. An unused record requires
no default answer, an assumption that matters for empty output types. -/
theorem unused :
    Works (fun (_ : Empty) (_ : Unit) (_ : Empty) => True)
      (fun _ (_ : Unit) => False) ∧
    ¬Nonempty (Unit → Unit → Empty) :=
  ⟨fun x => Empty.elim x,fun ⟨f⟩ => Empty.elim (f () ())⟩

end ReasonProblem.Answers
