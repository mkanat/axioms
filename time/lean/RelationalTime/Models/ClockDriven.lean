import RelationalTime.Models.ReturnMarkers

/-! Position rules at the resolution of a completed return (§3.5). The hand's
departure triggers a midpoint instruction for each moving creation. Coordinates
verify that all targets and clock creations can occupy the generated plane together. -/

namespace RelationalTime.Clock.ClockDriven
open RelationalSpace Intersections
open ReturnMarkers

abbrev Plane := ↥(generated Frame.seed.domain)

export ReturnMarkers (clockPoint)

def present (s : Persistent.State) (valid : Persistent.Valid s) (ms : List Unit)
    (row : List (ReturnMarkers.Point ms)) : Plane :=
  clockPoint s ms (readLatest (ReturnMarkers.comparison s valid ms) (endpoint ms (Ruler.origin ms)) row)

noncomputable def reflected (now a : Plane) : Plane :=
  ⟨directedPoint a now 2, reflect_mem (generated_closed _) a.property now.property⟩

private theorem reflection_iff (a now x : Plane) :
    Persistent.Mid a now x ↔ x = reflected now a := by
  rw [Persistent.Mid, Persistent.Midpoint, domain_midpoint_iff (generated_closed _), ← midpoint_interpretation,
    euclidean_injective.eq_iff, Subtype.ext_iff]
  simp only [reflected, directedPoint, along, diff, Prod.ext_iff]
  constructor <;> rintro ⟨hx, hy⟩ <;> constructor <;> linarith

/-- The same relational specification works simultaneously for every member
of the given family and for every presentation of the retained track. -/
theorem positions_exact {I : Type*} (anchor : I → Plane) (s : Persistent.State)
    (valid : Persistent.Valid s) (ms : List Unit) (row : List (Ruler.Point ms))
    (complete : ∀ p, p ∈ row) :
    let now := present s valid ms (row.map (endpoint ms))
    ∃! places : I → Plane, ∀ i, Persistent.Mid (anchor i) now (places i) := by
  dsimp only [present]
  rw [readLatest_correct s valid ms row complete]
  exact ⟨fun i => reflected _ (anchor i),
    fun i => (reflection_iff ..).mpr rfl,
    fun g h => funext fun i => (reflection_iff ..).mp (h i)⟩

/-- The proof indexes fixed references obtained by repeated copies of AB on the line
from A through B, starting one full side beyond B. -/
def anchorCoordinate (i : ℕ) : ℝ := (i : ℝ) + 2

noncomputable def anchorPoint (i : ℕ) : Plane :=
  ⟨(anchorCoordinate i, 0), by
    obtain ⟨K, _, dom, _⟩ := generated_coordinate_field ∅
    rw [Set.union_empty] at dom
    rw [dom]
    exact ⟨K.add_mem (natCast_mem K i) (by norm_num), K.zero_mem⟩⟩

private theorem clock_region (s : Persistent.State) (valid : Persistent.Valid s) (ms : List Unit)
    (p : ReturnMarkers.Point ms) :
    0 < (clockPoint s ms p).val.2 ∨
      (0 ≤ (clockPoint s ms p).val.1 ∧ (clockPoint s ms p).val.1 ≤ 1) := by
  induction ms with
  | nil =>
    change 0 < ((Persistent.position s p).2 : ℝ) ∨
      (0 ≤ ((Persistent.position s p).1 : ℝ) ∧ ((Persistent.position s p).1 : ℝ) ≤ 1)
    rw [Persistent.positions]
    cases p <;> norm_num
    exact ⟨by exact_mod_cast valid.1.le, by exact_mod_cast valid.2.1.le⟩
  | cons u ms ih =>
    cases p with
    | none =>
      right
      simp [clockPoint, position, ReturnMarkers.address, RatioPlane.Address.coords]
    | some q => exact ih q

private theorem follower_coordinates (s : Persistent.State) (ms : List Unit) (i : ℕ) :
    (reflected (clockPoint s ms (endpoint ms (Ruler.tip ms))) (anchorPoint i)).val =
      (-anchorCoordinate i, -2 * (ms.length : ℝ)) := by
  simp [reflected, tip_location, directedPoint, along, diff, anchorPoint]
  ring

/-- All the configurations contain the original clock, the fixed references,
and the persistent driven creations. The number of pairs indexes the
mathematician's finite family. -/
abbrev Members (ms : List Unit) (size : ℕ) :=
  ReturnMarkers.Point ms ⊕ (Fin size ⊕ Fin size)

/-- The visible track can have grown since the most recent departure. Only the
model stores which mark supplied the driven positions on that departure. -/
noncomputable def placeUsing (s : Persistent.State) (ms followed : List Unit) (size : ℕ) :
    Members ms size → Plane
  | .inl p => clockPoint s ms p
  | .inr (.inl i) => anchorPoint i
  | .inr (.inr i) => reflected (clockPoint s followed (endpoint followed (Ruler.tip followed))) (anchorPoint i)

/-- Collision check for the combined setup. This requires no disjointness
premise about the driven creations and the clock. -/
theorem distinct_places_using (s : Persistent.State) (valid : Persistent.Valid s) (ms followed : List Unit) (size : ℕ) :
    Function.Injective (placeUsing s ms followed size) := by
  have anchor_inj : Function.Injective anchorCoordinate := by
    intro i j eq
    have v : (i : ℝ) = j := by simpa [anchorCoordinate] using eq
    exact_mod_cast v
  have pos (i : Fin size) : 1 < anchorCoordinate i := by
    unfold anchorCoordinate
    linarith [Nat.cast_nonneg (α := ℝ) i.val]
  have clock_inj : Function.Injective (clockPoint s ms) := by
    intro p q eq
    apply ReturnMarkers.distinct_positions s valid ms
    simpa [clockPoint, Prod.ext_iff] using congrArg Subtype.val eq
  rintro (p | (i | i)) (q | (j | j)) eq
  · exact congrArg Sum.inl (clock_inj eq)
  all_goals have e := congrArg Subtype.val eq
  all_goals simp only [placeUsing] at e
  all_goals try simp only [follower_coordinates] at e
  all_goals simp only [anchorPoint, Prod.ext_iff] at e
  · rcases clock_region s valid ms p with y | x <;> linarith [e.1,e.2,pos j]
  · rcases clock_region s valid ms p with y | x <;> nlinarith [e.1,e.2,pos j,Nat.cast_nonneg (α := ℝ) followed.length]
  · rcases clock_region s valid ms q with y | x <;> linarith [e.1,e.2,pos i]
  · exact congrArg (fun t : Fin size => Sum.inr (Sum.inl t)) (Fin.ext (anchor_inj e.1))
  · linarith [e.1,pos i,pos j]
  · rcases clock_region s valid ms q with y | x <;> nlinarith [e.1,e.2,pos i,Nat.cast_nonneg (α := ℝ) followed.length]
  · linarith [e.1,pos i,pos j]
  · exact congrArg (fun t : Fin size => Sum.inr (Sum.inr t)) (Fin.ext (anchor_inj (neg_inj.mp e.1)))

/-- A single coherent comparison on clock, anchors and driven creations. -/
noncomputable def comparisonUsing (s : Persistent.State) (valid : Persistent.Valid s) (ms followed : List Unit)
    (size : ℕ) : ObserverAxioms.Comparison (Members ms size) :=
  Creation.restrict (domainComparison _) ⟨_, distinct_places_using s valid ms followed size⟩

/-- The departure targets use the latest mark on the visible track. -/
noncomputable abbrev place (s : Persistent.State) (ms : List Unit) (size : ℕ) :=
  placeUsing s ms ms size

theorem distinct_places (s : Persistent.State) (valid : Persistent.Valid s) (ms : List Unit) (size : ℕ) :
    Function.Injective (place s ms size) := distinct_places_using s valid ms ms size

noncomputable abbrev jointComparison (s : Persistent.State) (valid : Persistent.Valid s) (ms : List Unit)
    (size : ℕ) := comparisonUsing s valid ms ms size

/-- The target in the injective setup obeys the current reading for every return. -/
theorem obeys_reading (s : Persistent.State) (valid : Persistent.Valid s) (ms : List Unit)
    (row : List (Ruler.Point ms)) (full : ∀ p, p ∈ row) (i : Fin size) :
    Persistent.Mid (place s ms size (.inr (.inl i))) (present s valid ms (row.map (endpoint ms)))
      (place s ms size (.inr (.inr i))) := by
  unfold present
  rw [readLatest_correct s valid ms row full]
  exact (reflection_iff ..).mpr rfl

/-- Every two different completed returns give the same driven creation different targets. -/
theorem follower_moves_at_returns {j k : ℕ} (h : j < k) (i : Fin size) :
    place (Persistent.cycles j) (afterReturns j) size (.inr (.inr i)) ≠
    place (Persistent.cycles k) (afterReturns k) size (.inr (.inr i)) := by
  intro eq
  have y := congrArg (fun p : Plane => p.val.2) eq
  change (reflected _ _).val.2 = (reflected _ _).val.2 at y
  simp only [follower_coordinates, one_mark_per_return] at y
  have lt : (j : ℝ) < k := by exact_mod_cast h
  linarith

/-- Including the driven creations preserves every clock comparison used by the reader. -/
theorem clock_rankings_using (s : Persistent.State) (valid : Persistent.Valid s) (ms followed : List Unit)
    (size : ℕ) : (comparisonUsing s valid ms followed size).PreservesRanking
      (ReturnMarkers.comparison s valid ms) Sum.inl := by
  intro a b c d
  change dist (euclidean (clockPoint s ms a)) (euclidean (clockPoint s ms b)) <
    dist (euclidean (clockPoint s ms c)) (euclidean (clockPoint s ms d)) ↔
    (RatioPlane.separationRecord _ _).less (RatioPlane.separationRecord _ _) = true
  rw [← sq_lt_sq₀ dist_nonneg dist_nonneg, euclidean_dist_sq, euclidean_dist_sq, RatioPlane.Record.less_iff]
  simp only [RatioPlane.separationRecord_value]
  have physical (p q : ReturnMarkers.Point ms) : distanceSq (clockPoint s ms p) (clockPoint s ms q) =
      (RatioPlane.separation (position s ms p, position s ms q) : ℝ) := by
    dsimp [clockPoint, distanceSq, form, diff, RatioPlane.separation, RatioPlane.normSq]
    push_cast
    ring
  rw [physical, physical, Rat.cast_lt]
  rfl

theorem clock_rankings_agree (s : Persistent.State) (valid : Persistent.Valid s) (ms : List Unit)
    (size : ℕ) : (jointComparison s valid ms size).PreservesRanking
      (ReturnMarkers.comparison s valid ms) Sum.inl := clock_rankings_using s valid ms ms size

/-- The original off-track identities, together with the setup references and
the driven creations. They remain identifiable even when their positions change. -/
def assemblyOffTrack (ms : List Unit) (size : ℕ) : List (Members ms size) :=
  (offTrack ms).map Sum.inl ++ (List.finRange size).map (fun i => .inr (.inl i)) ++
    (List.finRange size).map (fun i => .inr (.inr i))

/-- Reading the entire assembly by identity and current comparisons works for
any presentation order, including on entry when the driven positions still
belong to the preceding departure. -/
theorem read_from_assembly (s : Persistent.State) (valid : Persistent.Valid s) (ms followed : List Unit)
    (size : ℕ) (ps : List (Members ms size)) (allHeld : ∀ p, p ∈ ps) :
    let C := comparisonUsing s valid ms followed size
    let origin := endpoint ms (Ruler.origin ms)
    readLatest C (.inl origin) (trackCandidates (assemblyOffTrack ms size) ps) =
      .inl (endpoint ms (Ruler.tip ms)) := by
  let project : Members ms size → Option (ReturnMarkers.Point ms) := Sum.elim some (fun _ => none)
  have filtered (xs : List (Members ms size)) :
      trackCandidates (assemblyOffTrack ms size) xs =
        (trackCandidates (offTrack ms) (xs.filterMap project)).map Sum.inl := by
    induction xs with
    | nil => rfl
    | cons p xs ih =>
      cases p with
      | inl p =>
        by_cases excluded : p ∈ offTrack ms <;>
          simp_all [trackCandidates, assemblyOffTrack, project, List.filter_cons]
      | inr extra =>
        cases extra <;> simp_all [trackCandidates, assemblyOffTrack, project, List.filterMap_cons]
  have complete (p : ReturnMarkers.Point ms) : p ∈ ps.filterMap project :=
    List.mem_filterMap.mpr ⟨.inl p, allHeld _, rfl⟩
  let origin := endpoint ms (Ruler.origin ms)
  have agrees (xs : List (ReturnMarkers.Point ms)) :
      readLatest (comparisonUsing s valid ms followed size) (.inl origin) (xs.map Sum.inl) =
        .inl (readLatest (ReturnMarkers.comparison s valid ms) origin xs) := by
    induction xs with
    | nil => rfl
    | cons p xs ih =>
      let best := readLatest (ReturnMarkers.comparison s valid ms) origin xs
      have test : DifferenceTest.answer (comparisonUsing s valid ms followed size)
          (.less, (.inl origin, .inl best), (.inl origin, .inl p)) =
          DifferenceTest.answer (ReturnMarkers.comparison s valid ms) (.less, (origin, best), (origin, p)) :=
        decide_eq_decide.mpr (clock_rankings_using s valid ms followed size origin best origin p)
      simp only [List.map_cons, readLatest]
      rw [ih, test]
      split <;> rfl
  dsimp only
  rw [filtered, agrees, read_from_apparatus s valid ms _ complete]

/-- The observer declares this position relation once. The hand leaving its
near stop selects the response. The point at the midpoint is read from the
marks held on that swing. -/
def response (before after : ObserverAxioms.Comparison Persistent.Point)
    (anchor now old target : Plane) : Prop :=
  if atStop before && !atStop after then Persistent.Mid anchor now target else target = old

theorem response_on_outward (s : Persistent.State) (valid : Persistent.Valid s)
    (start : s.hand.value = (handRecord .nearLeft).value) (ms : List Unit)
    (row : List (Ruler.Point ms)) (full : ∀ p, p ∈ row) (i : Fin size) (old : Plane) :
    let out := Persistent.swing .outward s
    let before := Persistent.comparison s valid
    let after := Persistent.comparison out (Persistent.swing_progress .outward s valid start).1
    let now := present out (Persistent.swing_progress .outward s valid start).1 ms (row.map (endpoint ms))
    ∀ x, response before after (anchorPoint i) now old x ↔ x = place out ms size (.inr (.inr i)) := by
  have out := Persistent.swing_progress .outward s valid start
  have entered := (atStop_iff s valid).mpr start
  have away : atStop (Persistent.comparison _ out.1) = false := by
    apply Bool.eq_false_iff.mpr
    intro still
    have atNear := (atStop_iff _ out.1).mp still
    have atFar := out.2.1
    rw [Persistent.hand_values.1] at atNear
    rw [Persistent.hand_values.2] at atFar
    linarith
  dsimp only
  intro x
  simp only [response, entered, away, Bool.not_false, Bool.and_self, ite_true, present]
  rw [readLatest_correct _ _ _ _ full]
  exact reflection_iff ..

/-- All previously held identities remain available when the return creates a mark. -/
def retainMember {ms : List Unit} {size : ℕ} : Members ms size → Members (() :: ms) size
  | .inl p => .inl (some p)
  | .inr member => .inr member

theorem retained_place (s : Persistent.State) (ms followed : List Unit) (size : ℕ)
    (p : Members ms size) :
    placeUsing s (() :: ms) followed size (retainMember p) = placeUsing s ms followed size p := by
  cases p with
  | inl p => exact Subtype.ext rfl
  | inr member => cases member <;> rfl

/-- At the hand's return position, adding the mark preserves every old
comparison, including comparisons involving anchors and driven creations. -/
theorem creation_preserves_all (s : Persistent.State) (valid : Persistent.Valid s)
    (ms followed : List Unit) (size : ℕ) :
    (comparisonUsing s valid (() :: ms) followed size).PreservesRanking
      (comparisonUsing s valid ms followed size) retainMember := by
  intro a b c d
  change (domainComparison _).lt (_, _) (_, _) ↔ (domainComparison _).lt (_, _) (_, _)
  simp only [Function.Embedding.coeFn_mk, retained_place]

/-- A model configuration at a hand stop. The two track records describe the
marks present and the mark whose position the driven creations currently use. -/
structure Assembly (phase : Phase) where
  clock : Persistent.State
  valid : Persistent.Valid clock
  atTurn : clock.hand.value = (handRecord phase).value
  marks : List Unit
  followed : List Unit

def Assembly.step (q : Assembly a) (move : Motion a b) : Assembly b where
  clock := Persistent.swing move q.clock
  valid := (Persistent.swing_progress move q.clock q.valid q.atTurn).1
  atTurn := (Persistent.swing_progress move q.clock q.valid q.atTurn).2.1
  marks := advance move q.marks
  followed := match move with
    | .outward => q.marks
    | .returning => q.followed

noncomputable def Assembly.position (q : Assembly phase) (size : ℕ) :=
  placeUsing q.clock q.marks q.followed size

theorem Assembly.step_marks (q : Assembly a) (move : Motion a b) :
    (q.step move).marks = respond (Persistent.comparison q.clock q.valid)
      (Persistent.comparison (q.step move).clock (q.step move).valid) q.marks :=
  (respond_on_swing move q.clock q.valid q.atTurn q.marks).symm

/-- In the joint execution compare the enlarged domain with the old domain
at the same hand position. The response and trigger are one change. -/
theorem Assembly.return_preserves (q : Assembly .nearRight) (size : ℕ) :
    let dest := q.step .returning
    (comparisonUsing dest.clock dest.valid dest.marks dest.followed size).PreservesRanking
      (comparisonUsing dest.clock dest.valid q.marks q.followed size) retainMember :=
  creation_preserves_all _ _ q.marks q.followed size

/-- Both legs implement the same observer rule. Its departure selects a unique
target using the current track; its return keeps the very same driven position. -/
theorem Assembly.step_positions (q : Assembly a) (move : Motion a b)
    (row : List (Ruler.Point (q.step move).marks)) (full : ∀ p, p ∈ row) (i : Fin size) :
    let dest := q.step move
    let now := present dest.clock dest.valid dest.marks (row.map (endpoint dest.marks))
    ∀ x, response (Persistent.comparison q.clock q.valid) (Persistent.comparison dest.clock dest.valid)
      (anchorPoint i) now (q.position size (.inr (.inr i))) x ↔ x = dest.position size (.inr (.inr i)) := by
  cases move with
  | outward =>
    exact response_on_outward q.clock q.valid q.atTurn q.marks row full i _
  | returning =>
    dsimp only
    intro x
    have tied := (atStop_iff _ (q.step .returning).valid).mpr (q.step .returning).atTurn
    simp only [response, tied, Bool.not_true, Bool.and_false, Bool.false_eq_true, ↓reduceIte]
    have fixed : clockPoint q.clock q.followed (endpoint q.followed (Ruler.tip q.followed)) =
        clockPoint (q.step .returning).clock q.followed (endpoint q.followed (Ruler.tip q.followed)) :=
      Subtype.ext ((tip_location ..).trans (tip_location ..).symm)
    change x = reflected _ _ ↔ x = reflected _ _
    rw [fixed]
    rfl

/-- One execution of the combined assembly, indexed only in the proof. -/
def run : ℕ → Assembly .nearLeft
  | 0 => ⟨Persistent.initial, Persistent.initial_valid, rfl, [], []⟩
  | n+1 => ((run n).step .outward).step .returning

theorem run_marks (n : ℕ) : (run n).marks = afterReturns n := by
  induction n with
  | zero => rfl
  | succ n ih =>
    rw [afterReturns_succ]
    exact congrArg (List.cons ()) ih

/-- At entry the new mark exists while the driven positions still use the
preceding tip. The departure from that return uses the newly created mark. -/
theorem run_entry_and_departure (n : ℕ) :
    (run (n+1)).followed = afterReturns n ∧
    ((run (n+1)).step .outward).followed = () :: afterReturns n :=
  ⟨run_marks n, (run_marks (n+1)).trans (afterReturns_succ n)⟩

theorem run_moves_on_departure (n : ℕ) (i : Fin size) :
    (run (n+1)).position size (.inr (.inr i)) ≠
      ((run (n+1)).step .outward).position size (.inr (.inr i)) := by
  intro same
  have height := congrArg (fun p : Plane => p.val.2) same
  simp only [Assembly.position, placeUsing, follower_coordinates,
    (run_entry_and_departure n).1, (run_entry_and_departure n).2, List.length_cons, Nat.cast_add_one] at height
  linarith

end RelationalTime.Clock.ClockDriven
