import ReasonProof.Search

/-! Complete local answers when the possible observations have been listed. -/
namespace ReasonProof.Reuse
open ReasonProblem.Structural
universe u v
variable {X : Type u} {C : Type v}
variable (start : X → Prop) (step : X → X → Prop) (holds : C → X → Prop)

theorem satisfies_or_not (finite : Listed (all C)) {K : C → Prop} (dec : ∀ c, K c ∨ ¬K c)
    (read : ∀ c x, holds c x ∨ ¬holds c x) (x : X) :
    Satisfies holds K x ∨ ¬Satisfies holds K x := by
  have point : ∀ c, (K c → holds c x) ∨ K c ∧ ¬holds c x :=
    fun c => (dec c).elim
      (fun k => (read c x).elim (fun p => .inl (fun _ => p)) (fun m => .inr ⟨k, m⟩))
      (fun n => .inl fun k => (n k).elim)
  exact (check point finite).elim (fun a => .inl fun c => a c True.intro)
    (fun ⟨c, _, k, m⟩ => .inr (fun t => m (t c k)))

theorem table_tests (finite : Listed (all C)) (same : ∀ c d : C, c = d ∨ c ≠ d)
    (read : ∀ c x, holds c x ∨ ¬holds c x)
    (bases : Listed start) (edges : Listed (fun p : X × X => step p.1 p.2)) :
    Tests start step holds := by
  intro K a c _
  rcases check (read c) bases with b|bad
  · have pair : ∀ p : X × X,
        (Satisfies holds K p.1 → holds c p.2) ∨ (Satisfies holds K p.1 ∧ ¬ holds c p.2) :=
      fun p => (satisfies_or_not holds finite (membership start step holds same a) read p.1).elim
        (fun k => (read c p.2).elim (fun g => .inl (fun _ => g)) (fun n => .inr ⟨k, n⟩))
        (fun n => .inl fun w => (n w).elim)
    rcases check pair edges with t|⟨p, s, k, m⟩
    · exact .inl ⟨b, fun x y => t (x, y)⟩
    exact .inr (.inr ⟨p.1, p.2, s, k, m⟩)
  exact .inr (.inl bad)

theorem table_result (finite : Listed (all C)) (same : ∀ c d : C, c = d ∨ c ≠ d)
    (read : ∀ c x, holds c x ∨ ¬holds c x)
    (bases : Listed start) (edges : Listed (fun p : X × X => step p.1 p.2)) :
    ∃ K, Prompt start step holds K ∧ Stable start step holds K ∧
      ∀ c, K c ↔ Best start step holds c :=
  finds_best start step holds finite same (table_tests start step holds finite same read bases edges)

end ReasonProof.Reuse
