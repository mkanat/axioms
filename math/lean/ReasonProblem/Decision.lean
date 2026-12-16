import ReasonProblem.FiniteRule

/-! A negative result for arbitrary deterministic strategies with no
uniform time bound. No restriction on the nature or size of the state. -/
namespace ReasonProblem.Decision
open Evidence
variable {S W Q A : Type}

abbrev Strategy (S Q A : Type) := S → Bool ⊕ (Q × (A → S))

inductive Returns (read : W → Q → A) (step : Strategy S Q A) (w : W) : S → Bool → Prop where
  | done {s b} : step s = .inl b → Returns read step w s b
  | query {s q k b} : step s = .inr (q,k) →
      Returns read step w (k (read w q)) b → Returns read step w s b

variable {read : W → Q → A} {step : Strategy S Q A} {w : W} {s : S} {b : Bool}

/-- Each terminating computation itself supplies a finite witness. -/
theorem replay (h : Returns read step w s b) :
    Local read (fun v => Returns read step v s b) w := by
  induction h with
  | done e => exact ⟨[],fun _ _ => .done e⟩
  | @query s q k b e _ ih =>
    obtain ⟨qs,g⟩ := ih
    refine ⟨q::qs,fun v agree => .query e ?_⟩
    rw [← agree q (List.mem_cons_self ..)]
    exact g v (fun i hi => agree i (List.mem_cons_of_mem q hi))

/-- Both answers have finite evidence if they are returned correctly. -/
theorem necessary {P : W → Prop}
    (total : ∀ w, ∃ b, Returns read step w s b)
    (correct : ∀ w b, Returns read step w s b → (b = true ↔ P w)) :
    Observable read P ∧ Observable read (fun w => ¬P w) := by
  constructor
  · intro w p
    obtain ⟨b,h⟩ := total w
    obtain ⟨qs,g⟩ := replay h
    exact ⟨qs, fun v a => (correct v _ (g v a)).mp ((correct w b h).mpr p)⟩
  · intro w no
    obtain ⟨b,h⟩ := total w
    obtain ⟨qs,g⟩ := replay h
    exact ⟨qs, fun v a p => no ((correct w b h).mp ((correct v _ (g v a)).mpr p))⟩

open StabilitySearch Completions FiniteRule

theorem impossible (rule : Strategy S FiniteRule.Q (Prop × Prop)) (start : S)
    (total : ∀ w : World, ∃ b, Returns answer rule w start b) :
    ¬∀ w b, Returns answer rule w start b → (b = true ↔ discrepancy w) := by
  intro ok
  obtain ⟨w,no,h⟩ := finite_rule.2.2
  exact h ((necessary total ok).2 w no)

end ReasonProblem.Decision
