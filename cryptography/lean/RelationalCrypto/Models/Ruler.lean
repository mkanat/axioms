import RelationalSpace.Finite.RulerGeometry

/-! Inspection counts represented on a finite spatial ruler (cryptography §4.1). -/

namespace RelationalCrypto.EvaluationCost
open RelationalSpace.Ruler

/-- A ruler with enough ticks contains a unique terminal marker for a finite
record of charged operations, including the empty record. -/
theorem terminal_marker (steps : List M) (events : List E) (fits : events.length ≤ steps.length) :
    ∃! p : Point steps, index steps p = events.length := by
  suffices exists_marker : ∃ p : Point steps, index steps p = events.length by
    obtain ⟨p, hp⟩ := exists_marker
    exact ⟨p, hp, fun q hq => index_injective steps (hq.trans hp.symm)⟩
  induction steps with
  | nil =>
    exact ⟨origin [], (origin_index []).trans (Nat.eq_zero_of_le_zero fits).symm⟩
  | cons m steps ih =>
    by_cases earlier : events.length ≤ steps.length
    · obtain ⟨p, hp⟩ := ih earlier
      exact ⟨some p, hp⟩
    · refine ⟨tip (m :: steps), ?_⟩
      rw [tip_index]
      simp only [List.length_cons] at fits ⊢
      omega

/-- At this stage a run has an endpoint on the ruler exactly when the
extensions already made suffice for its inspections. -/
theorem terminal_marker_iff (steps : List M) (events : List E) :
    (∃! p : Point steps, index steps p = events.length) ↔ events.length ≤ steps.length := by
  constructor
  · rintro ⟨p, hp, _⟩
    exact hp ▸ index_bound steps p
  · exact terminal_marker steps events

/-- Definition 1 on the constructed ruler. Comparing terminal markers using
betweenness and distinguishability orders runs by their counts of charged events. -/
theorem duration_iff (steps : List M) (p q : Point steps) :
    (comparison steps).Between (origin steps) p q ∧ p ≠ q ↔
      (marks steps p).length < (marks steps q).length := by
  change _ ↔ index steps p < index steps q
  have same : index steps p = index steps q ↔ p = q := (index_injective steps).eq_iff
  rw [between_iff, origin_index, ne_eq, ← same]
  omega

end RelationalCrypto.EvaluationCost
