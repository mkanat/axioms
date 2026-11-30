import RelationalCrypto.Observer.Ruler
import RelationalCrypto.Models.OfMeasure
import Mathlib.Data.Nat.Dist

/-! Interpret the mark-cancellation rule on the points actually created so far.
The number of marks is used only to prove the rule's properties. -/

namespace RelationalCrypto.Ruler

variable {M : Type*}

theorem shorter_iff (xs ys : List M) : shorter xs ys = true ↔ xs.length < ys.length := by
  induction xs generalizing ys with
  | nil => cases ys <;> simp [shorter]
  | cons x xs ih => cases ys <;> simp [shorter, ih]

theorem gap_length (xs ys : List M) : (gap xs ys).length = Nat.dist xs.length ys.length := by
  induction xs generalizing ys with
  | nil => cases ys <;> simp [gap, Nat.dist]
  | cons x xs ih => cases ys <;> simp [gap, ih, Nat.dist_succ_succ, Nat.dist_zero_right]

def index (steps : List M) (p : Point steps) := (marks steps p).length

theorem sameSize_iff (xs ys : List M) : sameSize xs ys = true ↔ xs.length = ys.length := by
  simp [sameSize, ← List.length_eq_zero_iff, gap_length, Nat.dist]
  omega

/-- Direct equality of mark records decides whether the order on those records ties. -/
def decideIntervalEquality {P : Type*} (interval : P → List M) (p q : P) :
    Decidable (Tied (fun p q => shorter (interval p) (interval q) = true) p q) :=
  decidable_of_iff (sameSize (interval p) (interval q) = true) (by
    simp only [sameSize_iff, Tied, shorter_iff]
    omega)

@[simp] theorem origin_index (steps : List M) : index steps (origin steps) = 0 := by
  induction steps with
  | nil => rfl
  | cons _ _ ih => exact ih

@[simp] theorem tip_index (steps : List M) : index steps (tip steps) = steps.length := by
  cases steps <;> rfl

theorem index_bound (steps : List M) (p : Point steps) : index steps p ≤ steps.length := by
  induction steps with
  | nil => exact le_rfl
  | cons m steps ih =>
    cases p with
    | none => exact le_rfl
    | some p => exact (ih p).trans (Nat.le_succ _)

theorem index_injective (steps : List M) : Function.Injective (index steps) := by
  induction steps with
  | nil => intro p q _; cases p; cases q; rfl
  | cons m steps ih =>
    rintro (_ | p) (_ | q) h
    · rfl
    · exact ((Nat.lt_succ_of_le (index_bound steps q)).ne' h).elim
    · exact ((Nat.lt_succ_of_le (index_bound steps p)).ne h).elim
    · exact congrArg some (ih h)

theorem less_iff (steps : List M) (p q : Point steps × Point steps) :
    less steps p q = true ↔
      Nat.dist (index steps p.1) (index steps p.2) < Nat.dist (index steps q.1) (index steps q.2) := by
  simp [less, shorter_iff, interval, gap_length, index]

/-- Axiom 5 chooses the outcome computed by cancelling marks. -/
def comparison (steps : List M) : Comparison (Point steps) :=
  let model := Comparison.ofMeasure
    (fun p : Point steps × Point steps => Nat.dist (index steps p.1) (index steps p.2))
    (fun _ _ => Nat.dist_comm ..) (by simp)
    (by intro a b h; simpa using Nat.dist_pos_of_ne (fun e => h (index_injective steps e)))
  Comparison.ofDecision (less steps) model (less_iff steps) (decideIntervalEquality (interval steps))

theorem preserves (m : M) (steps : List M) :
    (comparison (m :: steps)).PreservesRanking (comparison steps) some :=
  fun _ _ _ _ => Iff.rfl

theorem congruent_iff (steps : List M) (p q : Point steps × Point steps) :
    (comparison steps).Congruent p q ↔
      Nat.dist (index steps p.1) (index steps p.2) = Nat.dist (index steps q.1) (index steps q.2) := by
  change (¬ less steps p q = true) ∧ (¬ less steps q p = true) ↔ _
  rw [less_iff, less_iff]
  omega

/-- Every new edge ties the preceding one. -/
theorem successive_tie (m n : M) (steps : List M) :
    (comparison (n :: m :: steps)).Congruent
      (some (some (tip steps)), some (tip (m :: steps))) (some (tip (m :: steps)), none) := by
  apply (congruent_iff ..).mpr
  change Nat.dist (index steps (tip steps)) (m :: steps).length =
    Nat.dist (m :: steps).length (n :: m :: steps).length
  simp [Nat.dist]

private theorem ball_iff (steps : List M) (a b x : Point steps) :
    x ∈ (comparison steps).ball a b ↔
      Nat.dist (index steps a) (index steps x) ≤ Nat.dist (index steps a) (index steps b) := by
  rw [show (x ∈ (comparison steps).ball a b) = (comparison steps).Le (a,x) (a,b) from rfl,
    (comparison steps).le_iff, ← not_lt]
  exact not_congr (less_iff steps (a,b) (a,x))

/-- Definition 1 already agrees with inclusive order at every finite stage. -/
theorem between_iff (steps : List M) (a b c : Point steps) :
    (comparison steps).Between a b c ↔
      (index steps a ≤ index steps b ∧ index steps b ≤ index steps c) ∨
      (index steps c ≤ index steps b ∧ index steps b ≤ index steps a) := by
  rw [(comparison steps).between_iff]
  simp only [ball_iff, Nat.dist]
  constructor
  · intro h
    by_contra! outside
    by_cases near : Nat.dist (index steps c) (index steps a) ≤ Nat.dist (index steps c) (index steps b)
    · unfold Nat.dist at near
      have e := congrArg (index steps) (h a (by omega) near)
      omega
    · unfold Nat.dist at near
      have e := congrArg (index steps) (h c (by omega) (by omega))
      omega
  · intro h x ha hc
    apply index_injective steps
    omega

theorem preserves_between (m : M) (steps : List M) (a b c : Point steps) :
    (comparison (m :: steps)).Between (some a) (some b) (some c) ↔
      (comparison steps).Between a b c := by
  rw [between_iff, between_iff]
  rfl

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

/-- Definition 2 on the constructed ruler. Comparing terminal markers using
betweenness and distinguishability orders runs by their counts of charged events. -/
theorem duration_iff (steps : List M) (p q : Point steps) :
    (comparison steps).Between (origin steps) p q ∧ p ≠ q ↔
      (marks steps p).length < (marks steps q).length := by
  change _ ↔ index steps p < index steps q
  have same : index steps p = index steps q ↔ p = q := (index_injective steps).eq_iff
  rw [between_iff, origin_index, ne_eq, ← same]
  omega

end RelationalCrypto.Ruler
