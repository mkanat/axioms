import RelationalTime.Observer.ReturnMarkers
import RelationalTime.Models.PersistentWitness

/-! A readable marker for each return to the near stop (§3.4). The proof checks
the new rankings jointly with the moving clock at every finite stage. -/

namespace RelationalTime.Clock.ReturnMarkers
open RelationalSpace RatioPlane

/-- Record the effect of the observer's action on the finite domain of creations. -/
def respond (before after : ObserverAxioms.Comparison Persistent.Point) (marks : List Unit) :=
  match onHandChange before after with
  | .stay => marks
  | .createMark => () :: marks

theorem holding (before after : ObserverAxioms.Comparison Persistent.Point)
    (same : atStop before = atStop after) (marks : List Unit) : respond before after marks = marks := by
  simp [respond, same_stop_no_creation before after same]

abbrev Point : List Unit → Type
  | [] => Persistent.Point
  | _ :: marks => Option (Point marks)

def held : (marks : List Unit) → Persistent.Point → Point marks
  | [], p => p
  | _ :: marks, p => some (held marks p)

/-- The origin of the return ruler is the existing creation A. -/
def endpoint : (marks : List Unit) → Ruler.Point marks → Point marks
  | [], _ => .left
  | _ :: _, none => none
  | _ :: marks, some p => some (endpoint marks p)

/-- Put the return marks on the prolongation from C through A. Each step
copies CA. These records present the new pair rankings for Axiom 5. -/
def address (s : Persistent.State) : (marks : List Unit) → Point marks → Address Unit
  | [], p => Persistent.address s p
  | _ :: marks, none => (.blank (), ⟨[], () :: marks, (), []⟩)
  | _ :: marks, some p => address s marks p

/-- What can be presented at each stage: A initially, then every retained mark. -/
def currentMarks : (marks : List Unit) → List (Ruler.Point marks)
  | [] => [()]
  | _ :: marks => none :: (currentMarks marks).map some

def position (s : Persistent.State) (marks : List Unit) (p : Point marks) :=
  (address s marks p).coords

private theorem new_position (s : Persistent.State) (marks : List Unit) :
    position s (() :: marks) none = (0, -((marks.length : ℚ) + 1)) := by
  simp [position, address, Address.coords, Record.value, Record.blank]

private theorem height_bound (s : Persistent.State) (marks : List Unit) (p : Point marks) :
    -(marks.length : ℚ) ≤ (position s marks p).2 := by
  induction marks with
  | nil =>
    change 0 ≤ (Persistent.position s p).2
    rw [Persistent.positions]
    cases p <;> norm_num
  | cons u marks ih =>
    cases u
    cases p with
    | none => simp [new_position]
    | some p =>
      change -(((_ :: marks).length : ℕ) : ℚ) ≤ (position s marks p).2
      simp only [List.length_cons, Nat.cast_add, Nat.cast_one]
      linarith [ih p]

theorem distinct_positions (s : Persistent.State) (valid : Persistent.Valid s)
    (marks : List Unit) : Function.Injective (position s marks) := by
  induction marks with
  | nil => exact Persistent.distinct_positions valid
  | cons u marks ih =>
    cases u
    have fresh (p : Point marks) : position s (() :: marks) none ≠ position s marks p := by
      intro eq
      have y := congrArg Prod.snd ((new_position s marks).symm.trans eq)
      change -((marks.length : ℚ) + 1) = _ at y
      linarith [height_bound s marks p]
    rintro (_ | a) (_ | b) eq
    · rfl
    · exact (fresh b eq).elim
    · exact (fresh a eq.symm).elim
    · exact congrArg some (ih eq)

/-- The observer's decisions use its ordinal ranking records. Rational coordinates
certify that the combined table obeys the space paper's consistency conditions. -/
def comparison (s : Persistent.State) (valid : Persistent.Valid s) (marks : List Unit) :
    ObserverAxioms.Comparison (Point marks) :=
  let model := Creation.restrict RatioPlane.comparison ⟨position s marks, distinct_positions s valid marks⟩
  let d := fun p : Point marks × Point marks => separationRecord (address s marks p.1) (address s marks p.2)
  Comparison.ofDecision (fun p q => (d p).less (d q)) model
    (fun p q => by change _ ↔ separation _ < separation _; simp [d, position, separationRecord_value])
    (fun p q => decidable_of_iff ((d p).equal (d q) = true) (by
      simp [d, Tied, separationRecord_value, ← le_antisymm_iff, and_comm]))

/-- One response adds exactly the fresh label none and preserves all old answers
at the instant of creation, including comparisons involving moving points. -/
theorem creation_preserves (s : Persistent.State) (valid : Persistent.Valid s) (marks : List Unit) :
    (comparison s valid (() :: marks)).PreservesRanking (comparison s valid marks) some :=
  fun _ _ _ _ => Iff.rfl

theorem clock_preserved (s : Persistent.State) (valid : Persistent.Valid s) (marks : List Unit) :
    (comparison s valid marks).PreservesRanking (Persistent.comparison s valid) (held marks) := by
  induction marks with
  | nil => exact fun _ _ _ _ => Iff.rfl
  | cons _ marks ih => exact ih

theorem endpoint_position (s : Persistent.State) (marks : List Unit) (p : Ruler.Point marks) :
    position s marks (endpoint marks p) = (0, -(Ruler.index marks p : ℚ)) := by
  induction marks with
  | nil => simp [position, endpoint, address, Persistent.address, Address.coords, Ruler.index, Ruler.marks]
  | cons u marks ih =>
    cases u
    cases p with
    | none => simpa [endpoint, Ruler.index, Ruler.marks] using new_position s marks
    | some p => exact ih p

private theorem held_position (s : Persistent.State) (marks : List Unit) (p : Persistent.Point) :
    position s marks (held marks p) = Persistent.position s p := by
  induction marks with
  | nil => rfl
  | cons _ _ ih => exact ih

theorem positions_constructible (s : Persistent.State) (marks : List Unit) (p : Point marks) :
    let z := position s marks p
    ((z.1 : ℝ), (z.2 : ℝ)) ∈ Intersections.generated Intersections.Frame.seed.domain := by
  obtain ⟨K, _, dom, _⟩ := Intersections.generated_coordinate_field ∅
  rw [Set.union_empty] at dom
  rw [dom]
  exact ⟨SubfieldClass.ratCast_mem K _, SubfieldClass.ratCast_mem K _⟩

def clockPoint (s : Persistent.State) (ms : List Unit) (p : ReturnMarkers.Point ms) : Intersections.generated Intersections.Frame.seed.domain :=
  ⟨_, positions_constructible s ms p⟩

theorem tip_location (s : Persistent.State) (ms : List Unit) :
    (clockPoint s ms (endpoint ms (Ruler.tip ms))).val = (0, -(ms.length : ℝ)) := by
  simp [clockPoint, endpoint_position]

theorem step_copies_CA (s : Persistent.State) (valid : Persistent.Valid s) (marks : List Unit) :
    let next := () :: marks
    (comparison s valid next).Congruent
      (some (endpoint marks (Ruler.tip marks)), endpoint next (Ruler.tip next))
      (held next .corner, held next .left) := by
  dsimp only
  change (¬ _ = true) ∧ (¬ _ = true)
  simp only [Record.less_iff, separationRecord_value, not_lt, ← le_antisymm_iff]
  change separation (position s _ (held _ .corner), position s _ (held _ .left)) =
    separation (position s marks (endpoint marks (Ruler.tip marks)), position s _ (endpoint _ (Ruler.tip _)))
  simp [held_position, Persistent.positions, endpoint_position, separation, normSq]

open Intersections in
/-- At every extension the observer's two relations specify exactly the modeled
new endpoint, even when candidates range over the entire generated plane. -/
theorem nextMark_exact (s : Persistent.State) (marks : List Unit)
    (x : generated Frame.seed.domain) :
    NextMark (domainComparison _) (clockPoint s marks (held marks .corner))
      (clockPoint s marks (held marks .left)) (clockPoint s marks (endpoint marks (Ruler.tip marks))) x ↔
      x = clockPoint s (() :: marks) (endpoint (() :: marks) (Ruler.tip (() :: marks))) := by
  let corner := clockPoint s marks (held marks .corner)
  let origin := clockPoint s marks (held marks .left)
  let tip := clockPoint s marks (endpoint marks (Ruler.tip marks))
  let fresh := clockPoint s (() :: marks) (endpoint (() :: marks) (Ruler.tip (() :: marks)))
  let n : ℝ := marks.length
  have hn : 0 ≤ n := Nat.cast_nonneg _
  have hc : corner.val = (0, 1) := by simp [corner, clockPoint, held_position, Persistent.positions]
  have ha : origin.val = (0, 0) := by simp [origin, clockPoint, held_position, Persistent.positions]
  have ht : tip.val = (0, -n) := tip_location s marks
  have hf : fresh.val = (0, -(n+1)) := by simp [fresh, tip_location, n]
  have distinct : euclidean corner ≠ euclidean tip := by
    intro eq
    have h := congrArg Prod.snd (euclidean_injective eq)
    rw [hc, ht] at h
    change 1 = -n at h
    linarith
  have between : (domainComparison _).Between corner tip x ↔
      ∃ t : ℝ, 1 ≤ t ∧ x.val = directedPoint corner tip t := by
    rw [domain_between_iff (generated_closed _)]
    constructor
    · intro h
      obtain ⟨t, le, eq⟩ := h.right_mem_image_Ici_of_left_ne distinct
      exact ⟨t, le, euclidean_injective (eq.symm.trans (euclidean_directed _ _ _).symm)⟩
    · rintro ⟨t, le, eq⟩
      exact wbtw_iff_left_eq_or_right_mem_image_Ici.mpr
        (Or.inr ⟨t, le, (euclidean_directed _ _ _).symm.trans (congrArg euclidean eq.symm)⟩)
  change ((domainComparison _).Between corner tip x ∧
    (domainComparison _).Congruent (tip, x) (corner, origin)) ↔ x = fresh
  rw [between, domain_congruent, ← sq_eq_sq₀ dist_nonneg dist_nonneg, euclidean_dist_sq, euclidean_dist_sq,
    hc, ht, ha, Subtype.ext_iff, hf]
  constructor
  · rintro ⟨⟨t, le, placed⟩, tie⟩
    have left := congrArg Prod.fst placed
    have height := congrArg Prod.snd placed
    simp [directedPoint, along, diff] at left height
    have below : x.val.2 ≤ -n := by nlinarith [mul_nonneg (sub_nonneg.mpr le) (show 0 ≤ n+1 by linarith)]
    simp [distanceSq, form, diff, left] at tie
    exact Prod.ext left (by dsimp; rcases tie with h | h <;> linarith)
  · intro placed
    rw [placed]
    constructor
    · have pos : 0 < n+1 := by linarith
      refine ⟨1 + 1/(n+1), by linarith [one_div_pos.mpr pos], ?_⟩
      ext <;> simp [directedPoint, along, diff]
      field_simp [pos.ne']
      ring
    · simp [distanceSq, form, diff]

/-- Any two retained return marks can be ordered in the current configuration by
one Axiom 4 comparison. The indices on the right belong only to the proof. -/
theorem earlier_iff (s : Persistent.State) (valid : Persistent.Valid s) (marks : List Unit)
    (p q : Ruler.Point marks) :
    let origin := endpoint marks (Ruler.origin marks)
    (comparison s valid marks).lt (origin, endpoint marks p) (origin, endpoint marks q) ↔
      Ruler.index marks p < Ruler.index marks q := by
  dsimp only
  change (separationRecord _ _).less (separationRecord _ _) = true ↔ _
  rw [Record.less_iff, separationRecord_value, separationRecord_value]
  change separation (position s marks _, position s marks _) < separation (position s marks _, position s marks _) ↔ _
  simp [endpoint_position, separation, normSq, sq_lt_sq₀]

/-- Two intervals on the held track are ordered by the number of completed
returns between their respective marks. Both comparisons use the current snapshot. -/
theorem elapsed_returns_iff (s : Persistent.State) (valid : Persistent.Valid s) (marks : List Unit)
    (a b c d : Ruler.Point marks) (ab : Ruler.index marks a ≤ Ruler.index marks b)
    (cd : Ruler.index marks c ≤ Ruler.index marks d) :
    (comparison s valid marks).lt (endpoint marks a, endpoint marks b) (endpoint marks c, endpoint marks d) ↔
      Ruler.index marks b - Ruler.index marks a < Ruler.index marks d - Ruler.index marks c := by
  change (separationRecord _ _).less (separationRecord _ _) = true ↔ _
  rw [Record.less_iff, separationRecord_value, separationRecord_value]
  change separation (position s marks _, position s marks _) < separation (position s marks _, position s marks _) ↔ _
  simp only [endpoint_position, separation, normSq, sub_self, zero_pow (by decide : 2 ≠ 0),
    zero_mul, zero_add, neg_sub_neg]
  have left : (Ruler.index marks a : ℚ) ≤ Ruler.index marks b := by exact_mod_cast ab
  have right : (Ruler.index marks c : ℚ) ≤ Ruler.index marks d := by exact_mod_cast cd
  rw [sub_sq_comm (Ruler.index marks a : ℚ) (Ruler.index marks b),
    sub_sq_comm (Ruler.index marks c : ℚ) (Ruler.index marks d),
    sq_lt_sq₀ (sub_nonneg.mpr left) (sub_nonneg.mpr right),
    ← Nat.cast_sub ab, ← Nat.cast_sub cd, Nat.cast_lt]

/-- Equality of elapsed clock intervals is also directly readable as a tie. -/
theorem equal_elapsed_returns_iff (s : Persistent.State) (valid : Persistent.Valid s) (marks : List Unit)
    (a b c d : Ruler.Point marks) (ab : Ruler.index marks a ≤ Ruler.index marks b)
    (cd : Ruler.index marks c ≤ Ruler.index marks d) :
    (comparison s valid marks).Congruent (endpoint marks a, endpoint marks b) (endpoint marks c, endpoint marks d) ↔
      Ruler.index marks b - Ruler.index marks a = Ruler.index marks d - Ruler.index marks c := by
  unfold ObserverAxioms.Comparison.Congruent ObserverAxioms.Tied
  rw [elapsed_returns_iff s valid marks a b c d ab cd, elapsed_returns_iff s valid marks c d a b cd ab]
  omega

/-- The new marker is the unique farthest ruler point from A. -/
theorem latest_iff (s : Persistent.State) (valid : Persistent.Valid s) (marks : List Unit)
    (p : Ruler.Point marks) :
    (∀ q, ¬ (comparison s valid marks).lt (endpoint marks (Ruler.origin marks), endpoint marks p)
        (endpoint marks (Ruler.origin marks), endpoint marks q)) ↔ p = Ruler.tip marks := by
  simp only [earlier_iff, not_lt]
  constructor
  · intro last
    apply Ruler.index_injective marks
    exact le_antisymm (by simpa using Ruler.index_bound marks p) (last _)
  · rintro rfl q
    simpa using Ruler.index_bound marks q

theorem currentMarks_complete (marks : List Unit) (p : Ruler.Point marks) : p ∈ currentMarks marks := by
  induction marks with
  | nil => cases p; simp [currentMarks]
  | cons _ _ ih => cases p <;> simp [currentMarks, ih]

/-- Every complete presentation gives the same reading, in any order and even
with repetitions. The method also works before the first return. -/
theorem readLatest_correct (s : Persistent.State) (valid : Persistent.Valid s) (marks : List Unit)
    (points : List (Ruler.Point marks)) (complete : ∀ p, p ∈ points) :
    let C := comparison s valid marks
    let origin := endpoint marks (Ruler.origin marks)
    readLatest C origin (points.map (endpoint marks)) = endpoint marks (Ruler.tip marks) := by
  intro C origin
  have best (ps : List (Ruler.Point marks)) : ∃ q,
      readLatest C origin (ps.map (endpoint marks)) = endpoint marks q ∧
      ∀ p ∈ ps, Ruler.index marks p ≤ Ruler.index marks q := by
    induction ps with
    | nil => exact ⟨Ruler.origin marks, rfl, by simp⟩
    | cons p ps ih =>
      obtain ⟨q, answer, maximal⟩ := ih
      have test : DifferenceTest.answer C (.less, (origin, endpoint marks q), (origin, endpoint marks p)) = true ↔
          Ruler.index marks q < Ruler.index marks p := by
        simp only [DifferenceTest.answer, decide_eq_true_eq]
        exact earlier_iff s valid marks q p
      simp only [List.map_cons, readLatest, answer, test]
      split
      next farther =>
        exact ⟨p, rfl, fun x hx => (List.mem_cons.mp hx).elim (fun e => e ▸ le_rfl)
          (fun mem => (maximal x mem).trans farther.le)⟩
      next closer =>
        exact ⟨q, rfl, fun x hx => (List.mem_cons.mp hx).elim (fun e => e ▸ le_of_not_gt closer)
          (maximal x)⟩
  obtain ⟨q, answer, maximal⟩ := best points
  have last := maximal _ (complete (Ruler.tip marks))
  have bound := Ruler.index_bound marks q
  rw [← Ruler.tip_index marks] at bound
  exact answer.trans (congrArg (endpoint marks) (Ruler.index_injective marks (le_antisymm bound last)))

instance pointDecidableEq : (marks : List Unit) → DecidableEq (Point marks)
  | [] => inferInstanceAs (DecidableEq Persistent.Point)
  | _ :: ms =>
    letI := pointDecidableEq ms
    inferInstanceAs (DecidableEq (Option (Point ms)))

/-- The fixed setup identities other than the origin A, retained through creation. -/
def offTrack (ms : List Unit) : List (Point ms) :=
  [.right, .corner, .stopMark, .hand, .witness, .follower, .reflected].map (held ms)

/-- Decode a track identity in the model to verify the observer's identity filter. -/
private def asEndpoint : (ms : List Unit) → Point ms → Option (Ruler.Point ms)
  | [], .left => some ()
  | [], _ => none
  | _ :: _, none => some none
  | _ :: ms, some p => (asEndpoint ms p).map some

private theorem decode_endpoint (ms : List Unit) (p : Ruler.Point ms) :
    asEndpoint ms (endpoint ms p) = some p := by
  induction ms with
  | nil => cases p; rfl
  | cons u ms ih => cases p with
    | none => rfl
    | some p => simp [asEndpoint, endpoint, ih]

private theorem filter_single (ms : List Unit) (p : Point ms) :
    (asEndpoint ms p).map (endpoint ms) = (if p ∈ offTrack ms then none else some p) := by
  induction ms with
  | nil => cases p <;> decide
  | cons u ms ih =>
    cases p with
    | none => simp [offTrack, held, asEndpoint, endpoint]
    | some p =>
      have off : some p ∈ offTrack (u :: ms) ↔ p ∈ offTrack ms := by
        simp [offTrack, held]
      simp only [asEndpoint, Option.map_map, off]
      have eq := congrArg (Option.map (some : Point ms → Option (Point ms))) (ih p)
      simpa [Option.map_map, Function.comp_def, endpoint, apply_ite] using eq

/-- From any complete presentation of the assembled clock, deleting the known
off-track identities gives precisely the input required by the comparison reader. -/
theorem read_from_apparatus (s : Persistent.State) (valid : Persistent.Valid s) (ms : List Unit)
    (presented : List (Point ms)) (allHeld : ∀ p, p ∈ presented) :
    let C := comparison s valid ms
    readLatest C (endpoint ms (Ruler.origin ms)) (trackCandidates (offTrack ms) presented) =
      endpoint ms (Ruler.tip ms) := by
  have filtered (ps : List (Point ms)) : trackCandidates (offTrack ms) ps =
      (ps.filterMap (asEndpoint ms)).map (endpoint ms) := by
    rw [List.map_filterMap]
    induction ps with
    | nil => rfl
    | cons p ps ih =>
      simp only [trackCandidates, List.filter_cons, decide_eq_true_eq, List.filterMap_cons,
        filter_single] at ih ⊢
      split <;> simp_all
  rw [filtered]
  apply readLatest_correct
  intro p
  exact List.mem_filterMap.mpr ⟨endpoint ms p, allHeld _, decode_endpoint ms p⟩

/-- Entering the tie, including on a subdivided leg, depends only on the hand
at its start and finish. The reach of W has no part in triggering the rule. -/
theorem atStop_iff (s : Persistent.State) (valid : Persistent.Valid s) :
    atStop (Persistent.comparison s valid) = true ↔ s.hand.value = (handRecord .nearLeft).value := by
  simp only [atStop, DifferenceTest.answer, decide_eq_true_eq]
  change (¬ _ = true) ∧ (¬ _ = true) ↔ _
  simp only [Persistent.difference, Record.less_iff, separationRecord_value, not_lt]
  change separation (Persistent.position s _, Persistent.position s _) ≤
      separation (Persistent.position s _, Persistent.position s _) ∧
    separation (Persistent.position s _, Persistent.position s _) ≤
      separation (Persistent.position s _, Persistent.position s _) ↔ _
  simp only [Persistent.positions, separation, normSq, Persistent.hand_values.1]
  constructor
  · rintro ⟨h, k⟩
    nlinarith [valid.1]
  · intro h
    simp [h]

/-- At the two successive turns the comparison-triggered response agrees with
the cycle illustration: outward adds nothing, entry on return makes one mark. -/
theorem respond_on_swing (move : Motion a b) (s : Persistent.State) (valid : Persistent.Valid s)
    (start : s.hand.value = (handRecord a).value) (marks : List Unit) :
    respond (Persistent.comparison s valid)
      (Persistent.comparison (Persistent.swing move s) (Persistent.swing_progress move s valid start).1)
      marks = advance move marks := by
  have next := (Persistent.swing_progress move s valid start).2.1
  have atTurn (t : Persistent.State) (ht : Persistent.Valid t) (phase : Phase)
      (atPhase : t.hand.value = (handRecord phase).value) :
      atStop (Persistent.comparison t ht) = decide (phase = .nearLeft) := by
    cases phase with
    | nearLeft => exact (atStop_iff t ht).mpr atPhase
    | nearRight =>
      apply Bool.eq_false_iff.mpr
      intro tied
      have same := atPhase.symm.trans ((atStop_iff t ht).mp tied)
      norm_num [Persistent.hand_values.1, Persistent.hand_values.2] at same
  cases move <;> simp [respond, onHandChange, advance, atTurn _ _ _ start, atTurn _ _ _ next]

/-- External induction over completed returns. Both legs use the declared
comparison trigger, including the outward leg on which it does nothing. -/
def afterReturns : ℕ → List Unit
  | 0 => []
  | n + 1 =>
    let s := Persistent.cycles n
    let valid := (Persistent.repeated_cycles n).1
    let out := Persistent.swing_progress .outward s valid (congrArg Record.value (Persistent.returning_hand n))
    let before := Persistent.comparison s valid
    let away := Persistent.comparison (Persistent.swing .outward s) out.1
    let back := Persistent.comparison (Persistent.cycles (n+1)) (Persistent.repeated_cycles (n+1)).1
    respond away back (respond before away (afterReturns n))

theorem afterReturns_succ (n : ℕ) : afterReturns (n+1) = () :: afterReturns n := by
  let s := Persistent.cycles n
  have valid := (Persistent.repeated_cycles n).1
  have start := congrArg Record.value (Persistent.returning_hand n)
  have out := Persistent.swing_progress .outward s valid start
  change respond (Persistent.comparison (Persistent.swing .outward s) out.1)
    (Persistent.comparison (Persistent.swing .returning (Persistent.swing .outward s))
      (Persistent.swing_progress .returning _ out.1 out.2.1).1)
    (respond (Persistent.comparison s valid) (Persistent.comparison (Persistent.swing .outward s) out.1)
      (afterReturns n)) = () :: afterReturns n
  rw [respond_on_swing .outward s valid start, respond_on_swing .returning _ out.1 out.2.1]
  rfl

theorem one_mark_per_return (n : ℕ) : (afterReturns n).length = n := by
  induction n with
  | zero => rfl
  | succ n ih => simp [afterReturns_succ, ih]

/-- The earlier tip survives each later creation via the old-label inclusion. -/
private theorem retained_tip {i j : ℕ} (le : i ≤ j) :
    ∃ p : Ruler.Point (afterReturns j), Ruler.index (afterReturns j) p = i := by
  induction le with
  | refl => exact ⟨Ruler.tip _, (Ruler.tip_index _).trans (one_mark_per_return _)⟩
  | step _ ih =>
    obtain ⟨p, hp⟩ := ih
    rw [afterReturns_succ]
    exact ⟨some p, hp⟩

/-- At any later return, one current comparison puts the surviving earlier mark
strictly before the current reading found by the observer's search. -/
theorem ordered_returns {i j : ℕ} (earlier : i < j) :
    let marks := afterReturns j
    let C := comparison (Persistent.cycles j) (Persistent.repeated_cycles j).1 marks
    let origin := endpoint marks (Ruler.origin marks)
    ∃ p : Ruler.Point marks, Ruler.index marks p = i ∧
      C.lt (origin, endpoint marks p) (origin, readLatest C origin ((currentMarks marks).map (endpoint marks))) := by
  dsimp only
  obtain ⟨p, hp⟩ := retained_tip earlier.le
  refine ⟨p, hp, ?_⟩
  rw [readLatest_correct _ _ _ _ (currentMarks_complete _)]
  apply (earlier_iff _ _ _ _ _).mpr
  simpa only [hp, Ruler.tip_index, one_mark_per_return] using earlier

/-- Even as the clock moves and adds a mark, each retained track creation
keeps its old position. Thus a rule watching only an old mark and the origin
receives exactly the same difference at the next return. -/
theorem retained_marks_fixed (before after : Persistent.State) (marks : List Unit)
    (p : Ruler.Point marks) :
    position after (() :: marks) (some (endpoint marks p)) = position before marks (endpoint marks p) := by
  change position after marks (endpoint marks p) = _
  rw [endpoint_position, endpoint_position]

/-- The first return mark keeps tying the frame interval even while the
present advances. A rule waiting for this particular tie to break never fires. -/
theorem first_mark_stays_tied {n : ℕ} (hasFirst : 1 ≤ n) :
    let marks := afterReturns n
    let C := comparison (Persistent.cycles n) (Persistent.repeated_cycles n).1 marks
    ∃ first : Ruler.Point marks, Ruler.index marks first = 1 ∧
      C.Congruent (endpoint marks (Ruler.origin marks), endpoint marks first)
        (held marks .corner, held marks .left) := by
  dsimp only
  obtain ⟨first, index⟩ := retained_tip hasFirst
  refine ⟨first, index, ?_⟩
  change (¬ _ = true) ∧ (¬ _ = true)
  simp only [Record.less_iff, separationRecord_value, not_lt, ← le_antisymm_iff]
  change separation (position _ _ (held _ .corner), position _ _ (held _ .left)) =
    separation (position _ _ (endpoint _ (Ruler.origin _)), position _ _ (endpoint _ first))
  simp [held_position, Persistent.positions, endpoint_position, index, separation, normSq]

-- Subsequent reasoning uses the proved return equation. Unfolding the clock
-- simulation here would expand the hand's decision tables inside point types.
attribute [local irreducible] afterReturns

/-- Identify an existing track creation after extending the track by one. -/
def retainMark {marks next : List Unit} (extended : next = () :: marks)
    (p : Ruler.Point marks) : Ruler.Point next := by
  subst next
  exact some p

/-- A reading may return the whole collection of held track creations. Its
value strictly increases by inclusion with each extension. -/
theorem whole_track_grows {marks next : List Unit} (extended : next = () :: marks) :
    Set.range (retainMark extended) ⊂ (Set.univ : Set (Ruler.Point next)) := by
  subst next
  refine ⟨Set.subset_univ _, ?_⟩
  intro allOld
  obtain ⟨p, eq⟩ := allOld (Set.mem_univ (Ruler.tip (() :: marks)))
  cases (show some p = none from eq)

private theorem retained_index {marks next : List Unit} (extended : next = () :: marks)
    (p : Ruler.Point marks) : Ruler.index next (retainMark extended p) = Ruler.index marks p := by
  subst next
  rfl

/-- Compare two held marks from the origin at this return. -/
def EarlierAt (n : ℕ) (p q : Ruler.Point (afterReturns n)) : Prop :=
  let marks := afterReturns n
  let origin := endpoint marks (Ruler.origin marks)
  (comparison (Persistent.cycles n) (Persistent.repeated_cycles n).1 marks).lt
    (origin, endpoint marks p) (origin, endpoint marks q)

/-- Any single-mark reading that advances from setup at every return must
select the latest mark every time. The premise is an Axiom 4 comparison of
two creations in the same later snapshot, without a maximality premise. -/
theorem advancing_mark_iff_latest (select : (n : ℕ) → Ruler.Point (afterReturns n)) :
    (∀ n, EarlierAt (n+1) (retainMark (afterReturns_succ n) (select n)) (select (n+1))) ↔
      ∀ n, select n = Ruler.tip (afterReturns n) := by
  have step (n : ℕ) : EarlierAt (n+1) (retainMark (afterReturns_succ n) (select n)) (select (n+1)) ↔
      Ruler.index (afterReturns n) (select n) < Ruler.index (afterReturns (n+1)) (select (n+1)) := by
    simpa only [EarlierAt, retained_index] using earlier_iff (Persistent.cycles (n+1))
      (Persistent.repeated_cycles (n+1)).1 (afterReturns (n+1))
      (retainMark (afterReturns_succ n) (select n)) (select (n+1))
  constructor
  · intro advances n
    apply Ruler.index_injective
    rw [Ruler.tip_index, one_mark_per_return]
    induction n with
    | zero => exact Nat.eq_zero_of_le_zero ((Ruler.index_bound _ _).trans_eq (one_mark_per_return 0))
    | succ n ih =>
      have lower := (step n).mp (advances n)
      have upper := (Ruler.index_bound _ (select (n+1))).trans_eq (one_mark_per_return (n+1))
      omega
  · intro latest n
    apply (step n).mpr
    simp [latest, one_mark_per_return]

end RelationalTime.Clock.ReturnMarkers
