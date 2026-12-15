import RelationalCrypto.Observer.InspectionWork
import RelationalTime.Models.ReturnMarkers
import RelationalSpace.Finite.RulerGeometry

/-! Inspection work on a common finite ruler, with an optional oscillator illustration (§4.1). -/

namespace RelationalTime

/-- One entry in the inspection log per completed return. -/
def Clock.cycle (marks : List Unit) := () :: marks

/-- Illustrate each executed question by one oscillator cycle on the witness ruler. -/
def InspectionTree.runWithClock (read : Q → Bool) (marks : List Unit) :
    InspectionTree Q → (Bool × List Q) × List Unit
  | .verdict v => ((v, []), marks)
  | .inspect q next =>
    let answer := read q
    let (result, terminal) := (next answer).runWithClock read (Clock.cycle marks)
    ((result.1, q :: result.2), terminal)

/-- The illustrative ruler has one extra endpoint for each question on the actual branch. -/
theorem InspectionTree.runWithClock_spec (tree : InspectionTree Q) (read : Q → Bool) (marks : List Unit) :
    tree.runWithClock read marks = (tree.run read, (tree.run read).2.reverse.map (fun _ => ()) ++ marks) := by
  induction tree generalizing marks with
  | verdict => rfl
  | inspect q next ih =>
    simp [runWithClock, run, ih, Clock.cycle, List.map_append, List.append_assoc]

end RelationalTime

namespace RelationalTime.Clock

/-- Check the same hand-to-anchor tie that triggers the time paper's rule. -/
theorem explicit_phase_inspection {n : ℕ} (s : Stage n) (phase : Phase) (marks : List Unit) :
    let question := (s.hand, s.c, s.a)
    let answers := fun q : s.Label × s.Label × s.Label =>
      @decide (tied (s.laws phase) q.2.1 q.1 q.2.2) (Classical.propDecidable _)
    (InspectionTree.inspect question .verdict).runWithClock answers marks =
      ((decide (phase = .home), [question]), cycle marks) := by
  simp [InspectionTree.runWithClock, s.tie_iff]

end RelationalTime.Clock

namespace RelationalCrypto.InspectionRuler
open RelationalTime RelationalSpace RelationalSpace.Ruler

/-- After one return per question the accumulated log has one entry per
return mark. The other three labels are the hand and its anchors. -/
theorem marks_if_one_return_per_inspection (tree : InspectionTree Q) (read : Q → Bool)
    (marks : List Unit) :
    (tree.runWithClock read marks).2.length + 3 =
      Fintype.card (Clock.after (marks.length + (tree.run read).2.length)).Label := by
  simp [InspectionTree.runWithClock_spec, Clock.size, Nat.add_comm]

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

/-- the inspection metric on the constructed ruler. Comparing terminal markers using
betweenness and distinguishability orders runs by their counts of charged events. -/
theorem duration_iff (steps : List M) (p q : Point steps) :
    (comparison steps).Between (origin steps) p q ∧ p ≠ q ↔
      (marks steps p).length < (marks steps q).length := by
  change _ ↔ index steps p < index steps q
  have same : index steps p = index steps q ↔ p = q := (index_injective steps).eq_iff
  rw [between_iff, origin_index, ne_eq, ← same]
  omega

/-- On a common witness ruler, the inspection metric compares the inspection counts of
two runs when the markers record just their inspections. -/
theorem inspection_duration (steps : List M) (p q : Ruler.Point steps)
    (first second : List DifferenceTest)
    (hp : Ruler.index steps p = first.length)
    (hq : Ruler.index steps q = second.length) :
    (Ruler.comparison steps).Between (Ruler.origin steps) p q ∧ p ≠ q ↔
      first.length < second.length := by
  rw [← hp, ← hq]
  exact duration_iff steps p q

/-- Any two finite inspection runs admit a common ruler for the inspection metric.
Its endpoints witness their costs even when neither observer keeps a record. -/
theorem finite_run_ruler (first : InspectionTree Q) (readFirst : Q → Bool)
    (second : InspectionTree R) (readSecond : R → Bool) :
    ∃ (steps : List Unit) (p q : Ruler.Point steps),
      Ruler.index steps p = (first.run readFirst).2.length ∧
      Ruler.index steps q = (second.run readSecond).2.length ∧
      ((Ruler.comparison steps).Between (Ruler.origin steps) p q ∧ p ≠ q ↔
        (first.run readFirst).2.length < (second.run readSecond).2.length) := by
  let a := (first.run readFirst).2
  let b := (second.run readSecond).2
  let steps := a.map (fun _ => ()) ++ b.map (fun _ => ())
  obtain ⟨p, hp, _⟩ := terminal_marker steps a (by simp [steps])
  obtain ⟨q, hq, _⟩ := terminal_marker steps b (by simp [steps])
  exact ⟨steps, p, q, hp, hq, by
    change _ ↔ a.length < b.length
    rw [← hp, ← hq]
    exact duration_iff steps p q⟩

end RelationalCrypto.InspectionRuler
