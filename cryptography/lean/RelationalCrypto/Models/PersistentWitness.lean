import RelationalCrypto.Observer.PersistentWitness
import RelationalCrypto.Models.Clock
import RelationalSpace.Finite.Tables

/-! A geometric model of the clock and its followers. Distinct modeled witness
positions can give identical answers to every inspection on the clock creations. -/

open RelationalSpace

namespace RelationalCrypto.Clock.Persistent
open RatioPlane

private theorem hand_values :
    (handRecord .nearLeft).value = 1/3 ∧ (handRecord .nearRight).value = 2/3 := by
  norm_num [handRecord, Record.value]

/-- The hand lies inside the base and the witness lies ahead of the corner. -/
def Valid (s : State) := 0 < s.hand.value ∧ s.hand.value < 1 ∧ 0 < s.reach.value

theorem initial_valid : Valid initial := by
  simp [Valid, initial, hand_values.1]
  norm_num

/-- Model solution of the held-pair law. The observer's rule only specifies
which pair stays fixed. `held_difference_exact` verifies this solution. -/
def followHand (s : State) (nextHand : Record Unit) : State :=
  let change := nextHand.sub s.hand
  let travel := if change.isPositive then change else change.neg
  ⟨nextHand, s.reach.add travel⟩

def swing (move : Motion a b) (s : State) : State :=
  match move with
  | .outward => followHand s (handRecord .nearRight)
  | .returning => followHand s (handRecord .nearLeft)

theorem reach_after (s : State) (h : Record Unit) :
    (followHand s h).reach.value = s.reach.value + |h.value - s.hand.value| := by
  dsimp only [followHand]
  split
  next pos => rw [Record.positive_iff, Record.sub_value] at pos; simp [abs_of_pos pos]
  next neg => rw [Record.positive_iff, Record.sub_value, not_lt] at neg; simp [abs_of_nonpos neg]

theorem follow_valid {s : State} (valid : Valid s) {h : Record Unit}
    (inside : 0 < h.value ∧ h.value < 1) : Valid (followHand s h) :=
  ⟨inside.1, inside.2, (reach_after s h).symm ▸ add_pos_of_pos_of_nonneg valid.2.2 (abs_nonneg _)⟩

def position (s : State) (p : Point) := (address s p).coords

private theorem positions (s : State) :
    position s = fun
      | .left => (0,0)
      | .right => (1,0)
      | .corner => (0,1)
      | .stopMark => (0,1/3)
      | .hand => (s.hand.value,0)
      | .witness => (s.reach.value,1)
      | .follower => (s.reach.value/2,1)
      | .reflected => (-s.reach.value,1) := by
  funext p
  cases p <;> simp [position, address, Address.coords, hand_values.1]
  ring

theorem distinct_positions {s : State} (h : Valid s) : Function.Injective (position s) := by
  obtain ⟨low, high, ahead⟩ := h
  intro p q same
  rw [positions] at same
  cases p <;> cases q <;> first | rfl | (simp only [Prod.mk.injEq] at same; obtain ⟨hx, hy⟩ := same; exfalso; linarith)

/-- All comparisons, including those involving the follower, obey space §2.1
simultaneously. The Boolean decisions use only the constructed records. -/
def comparison (s : State) (h : Valid s) : Comparison Point :=
  let model := Creation.restrict RatioPlane.comparison ⟨position s, distinct_positions h⟩
  let d := difference s
  Comparison.ofDecision (fun p q => (d p).less (d q)) model
    (fun p q => by
      change _ ↔ separation _ < separation _
      simp [d, difference, position, separationRecord_value])
    (fun p q => decidable_of_iff ((d p).equal (d q) = true) (by
      simp [d, difference, Tied, ← le_antisymm_iff, and_comm]))

/-- Proof-side enumeration in creation order, with the equilateral frame first. -/
def setupOrder : Fin 8 ≃ Point where
  toFun := ![.left, .right, .corner, .stopMark, .hand, .witness, .follower, .reflected]
  invFun
    | .left => 0 | .right => 1 | .corner => 2 | .stopMark => 3
    | .hand => 4 | .witness => 5 | .follower => 6 | .reflected => 7
  left_inv := by intro i; fin_cases i <;> rfl
  right_inv := by intro p; cases p <;> rfl

theorem setup_by_creation : Creation.ByCreation
    (Creation.restrict (comparison initial initial_valid) setupOrder.toEmbedding) :=
  Creation.realize_finite_table _

/-- The three frame vertices have the same rankings as the original seed. -/
theorem frame_preserves_seed (s : State) (valid : Valid s) (seed : equilateralSeed.Valid) :
    let vertex : equilateralSeed.Point → Point := fun
      | some (some ()) => .left | some none => .right | none => .corner
    (comparison s valid).PreservesRanking (equilateralSeed.comparison seed) vertex := by
  intro vertex
  have same (p : equilateralSeed.Point) : position s (vertex p) = equilateralSeed.coords p := by
    change Option (Option Unit) at p
    rcases p with _ | (_ | u)
    all_goals try cases u
    all_goals simp only [vertex, positions]; decide +kernel
  intro a b c d
  change (difference _ _).less (difference _ _) = true ↔ equilateralSeed.less _ _ = true
  rw [equilateralSeed.less_iff]
  simp only [Record.less_iff, difference, separationRecord_value]
  change RatioPlane.separation (position s (vertex a), position s (vertex b)) <
    RatioPlane.separation (position s (vertex c), position s (vertex d)) ↔ _
  rw [same, same, same, same]
  rfl

/-- Every nonempty sequence of genuine hand movements strictly increases
the witness displacement. Comparisons here belong to the proof of the law. -/
inductive Later (s : State) : State → Prop where
  | movement (h : Record Unit) (changed : h.value ≠ s.hand.value) : Later s (followHand s h)
  | thenMove {t : State} (earlier : Later s t) (h : Record Unit) (changed : h.value ≠ t.hand.value) :
      Later s (followHand t h)

theorem reach_strict {s t : State} (later : Later s t) : s.reach.value < t.reach.value := by
  induction later with
  | movement h changed => simpa [reach_after] using abs_pos.mpr (sub_ne_zero.mpr changed)
  | thenMove _ h changed ih =>
    exact ih.trans (by rw [reach_after]; exact lt_add_of_pos_right _ (abs_pos.mpr (sub_ne_zero.mpr changed)))

theorem never_returns {s t : State} (later : Later s t) :
    position s .witness ≠ position t .witness := by
  simpa [positions] using (reach_strict later).ne

/-- Splitting one leg at an intermediate hand position gives the same witness
position. A reversal is handled by the following leg. -/
theorem subdivide (s : State) (middle last : Record Unit)
    (between : (s.hand.value ≤ middle.value ∧ middle.value ≤ last.value) ∨
      (last.value ≤ middle.value ∧ middle.value ≤ s.hand.value)) :
    position (followHand (followHand s middle) last) .witness = position (followHand s last) .witness := by
  simp only [positions, Prod.mk.injEq, and_true, reach_after]
  change s.reach.value + |middle.value - s.hand.value| + |last.value - middle.value| = _
  rcases between with ⟨hm, hl⟩ | ⟨hl, hm⟩
  · rw [abs_of_nonneg (sub_nonneg.mpr hm), abs_of_nonneg (sub_nonneg.mpr hl),
        abs_of_nonneg (sub_nonneg.mpr (hm.trans hl))]
    ring
  · rw [abs_of_nonpos (sub_nonpos.mpr hm), abs_of_nonpos (sub_nonpos.mpr hl),
        abs_of_nonpos (sub_nonpos.mpr (hl.trans hm))]
    ring

/-- A swing of the two-state oscillator supplies actual nonzero motion and
preserves a valid setup. The very same rule is available at its destination. -/
theorem swing_progress (move : Motion a b) (s : State) (valid : Valid s)
    (atStart : s.hand.value = (handRecord a).value) :
    Valid (swing move s) ∧ (swing move s).hand.value = (handRecord b).value ∧ Later s (swing move s) := by
  cases move <;> refine ⟨follow_valid valid ?_, rfl, .movement _ ?_⟩ <;>
    norm_num [hand_values.1, hand_values.2] at atStart ⊢ <;> rw [atStart] <;> norm_num

/-- Index repeated applications in the proof. The motion has no counter input. -/
def cycles : ℕ → State
  | 0 => initial
  | n + 1 => swing .returning (swing .outward (cycles n))

private theorem returning_hand (n : ℕ) : (cycles n).hand = handRecord .nearLeft := by
  cases n <;> rfl

/-- The oscillator can repeat arbitrarily many complete cycles, always
returning its hand and strictly advancing the same witness. -/
theorem repeated_cycles (n : ℕ) :
    Valid (cycles n) ∧ Later (cycles n) (cycles (n+1)) := by
  have one (k : ℕ) (valid : Valid (cycles k)) :
      Valid (cycles (k+1)) ∧ Later (cycles k) (cycles (k+1)) := by
    obtain ⟨out, atTurn, moved⟩ := swing_progress .outward (cycles k) valid (congrArg Record.value (returning_hand k))
    refine ⟨(swing_progress .returning _ out atTurn).1, moved.thenMove _ ?_⟩
    rw [atTurn, hand_values.1, hand_values.2]
    norm_num
  have valid : ∀ k, Valid (cycles k) := by
    intro k
    induction k with
    | zero => exact initial_valid
    | succ k ih => exact (one k ih).1
  exact ⟨valid n, (one n (valid n)).2⟩

private theorem cycle_reach_succ (n : ℕ) :
    (cycles (n+1)).reach.value = (cycles n).reach.value + 2/3 := by
  change (followHand (followHand (cycles n) _) _).reach.value = _
  rw [reach_after, reach_after]
  change _ + |(handRecord .nearRight).value - (cycles n).hand.value| +
    |(handRecord .nearLeft).value - (handRecord .nearRight).value| = _
  rw [returning_hand, hand_values.1, hand_values.2]
  norm_num
  ring

set_option maxHeartbeats 4000000 in
/-- At the third and fourth returns, the witness occupies different modeled
positions while every strict comparison and every tie on the eight creations
has the same answer. The cycle indices and coordinates are proof data. -/
theorem indistinguishable_returns :
    position (cycles 3) .witness ≠ position (cycles 4) .witness ∧
    (comparison (cycles 4) (repeated_cycles 4).1).PreservesRanking
      (comparison (cycles 3) (repeated_cycles 3).1) id := by
  refine ⟨never_returns (repeated_cycles 3).2, ?_⟩
  have base : (cycles 0).reach.value = 1 := by simp [cycles, initial]
  have three : (cycles 3).reach.value = 3 := by
    linarith [cycle_reach_succ 0, cycle_reach_succ 1, cycle_reach_succ 2]
  have four : (cycles 4).reach.value = 11/3 := by linarith [cycle_reach_succ 3]
  intro a b c d
  change (difference (cycles 4) (a,b)).less (difference (cycles 4) (c,d)) = true ↔
    (difference (cycles 3) (a,b)).less (difference (cycles 3) (c,d)) = true
  simp only [Record.less_iff, difference, separationRecord_value]
  change separation (position (cycles 4) a, position (cycles 4) b) <
      separation (position (cycles 4) c, position (cycles 4) d) ↔
    separation (position (cycles 3) a, position (cycles 3) b) <
      separation (position (cycles 3) c, position (cycles 3) d)
  simp only [positions, three, four, returning_hand, hand_values.1]
  cases a <;> cases b <;> cases c <;> cases d <;> decide +kernel

/-- An adaptive static reading of the clock's existing creations follows the
same branch and gives the same verdict at these two returns. -/
theorem same_static_reading (reader : EvaluationCost.InspectionTree
    (EvaluationCost.DifferenceTest × (Point × Point) × (Point × Point))) :
    reader.evaluate (EvaluationCost.DifferenceTest.answer (comparison (cycles 4) (repeated_cycles 4).1)) =
      reader.evaluate (EvaluationCost.DifferenceTest.answer (comparison (cycles 3) (repeated_cycles 3).1)) := by
  apply congrArg (fun read => reader.evaluate read)
  funext ⟨test, ⟨a,b⟩, c,d⟩
  have ranks := indistinguishable_returns.2
  cases test
  · exact decide_eq_decide.mpr (ranks a b c d)
  · exact decide_eq_decide.mpr (ranks.congruent a b c d)

/-- Each nonzero monotone part can itself be split into two nonzero parts,
with exactly the same final witness. No minimum size of movement is prescribed. -/
theorem refine_movement (s : State) (last : Record Unit) (moved : last.value ≠ s.hand.value) :
    ∃ h : Record Unit, Later s (followHand s h) ∧ Later (followHand s h) (followHand (followHand s h) last) ∧
      position (followHand (followHand s h) last) .witness = position (followHand s last) .witness := by
  let unit := Record.unit ()
  let h := (s.hand.add last).mul (unit.add unit).inv
  have half : h.value = (s.hand.value + last.value)/2 := by simp [h, unit]; ring
  refine ⟨h, .movement _ (by rw [half]; intro same; apply moved; linarith),
    .movement _ (by change last.value ≠ h.value; rw [half]; intro same; apply moved; linarith), subdivide _ _ _ ?_⟩
  rw [half]
  rcases le_total s.hand.value last.value with less | greater
  · left; constructor <;> linarith
  · right; constructor <;> linarith

/-- The oscillator and witness move congruent distances even on a partial leg.
The positions on the two sides of a move are expressions in the proof. -/
theorem equal_travel (s : State) (h : Record Unit) :
    separation (position s .witness, position (followHand s h) .witness) =
      separation (position s .hand, position (followHand s h) .hand) := by
  have dest : (followHand s h).hand = h := rfl
  simp [positions, separation, normSq, reach_after, dest, sq_abs]

open Intersections

private abbrev Plane := generated Frame.seed.domain

/-- Each modeled position can be obtained in the plane constructed from the
frame. Previous positions need not survive as extra creations. -/
def inPlane (s : State) (p : Point) : Plane :=
  let z := position s p
  ⟨((z.1 : ℝ), (z.2 : ℝ)), by
    obtain ⟨K, _, dom, _⟩ := generated_coordinate_field ∅
    rw [Set.union_empty] at dom
    change _ ∈ generated Frame.seed.domain
    rw [dom]
    exact ⟨SubfieldClass.ratCast_mem K _, SubfieldClass.ratCast_mem K _⟩⟩

/-- The same table supplies every strict comparison on the fixed creations
as their positions in the generated plane. This also transports ties. -/
theorem plane_agrees (s : State) (valid : Valid s) :
    (domainComparison Plane).PreservesRanking (comparison s valid) (inPlane s) := by
  intro a b c d
  change dist (euclidean _) (euclidean _) < dist (euclidean _) (euclidean _) ↔
    (difference s (a,b)).less (difference s (c,d)) = true
  rw [← sq_lt_sq₀ dist_nonneg dist_nonneg, euclidean_dist_sq, euclidean_dist_sq, Record.less_iff]
  simp only [difference, separationRecord_value]
  have physical (p q : Point) : distanceSq (inPlane s p) (inPlane s q) =
      (RatioPlane.separation (position s p, position s q) : ℝ) := by
    dsimp [inPlane, distanceSq, form, diff, RatioPlane.separation, normSq]
    push_cast
    ring
  rw [physical, physical, Rat.cast_lt]
  rfl

/-- This is the paper's relational specification of a midpoint. -/
def Mid (a x b : Plane) : Prop :=
  (domainComparison Plane).Between a x b ∧ (domainComparison Plane).Congruent (x, a) (x, b)

private theorem mid_iff (a x b : Plane) : Mid a x b ↔ x.val = directedPoint a.val b.val (1/2) := by
  rw [Mid, domain_midpoint_iff (generated_closed _), ← midpoint_interpretation]
  exact euclidean_injective.eq_iff

/-- Both instructions have a unique simultaneous solution for each witness
position. The first follower bisects the corner–witness segment. The other
keeps the corner at the midpoint of itself and the witness. -/
theorem followers_exact (s : State) (f g : Plane) :
    (Mid (inPlane s .corner) f (inPlane s .witness) ∧ Mid (inPlane s .witness) (inPlane s .corner) g) ↔
      f = inPlane s .follower ∧ g = inPlane s .reflected := by
  simp only [mid_iff, Subtype.ext_iff, inPlane, positions, directedPoint, along, diff,
    Prod.ext_iff, Rat.cast_zero, Rat.cast_one, Rat.cast_div, Rat.cast_ofNat, Rat.cast_neg]
  constructor <;> rintro ⟨⟨a,b⟩,c,d⟩ <;> constructor <;> constructor <;> linarith

/-- Histories that reach the same witness position agree on both followers,
regardless of the phase of the hand or the representation of the position. -/
theorem followers_depend_only_on_witness (s t : State)
    (same : position s .witness = position t .witness) :
    position s .follower = position t .follower ∧ position s .reflected = position t .reflected := by
  have reach : s.reach.value = t.reach.value := congrArg Prod.fst same
  simp only [positions, reach, and_self]

/-- The permitted witness positions, specified with comparisons in the
constructed plane. B is closer than A and CW is at least as long as AB. -/
def WitnessTrack (s : State) (x : Plane) : Prop :=
  let a := inPlane s .left
  let b := inPlane s .right
  let c := inPlane s .corner
  domainParallel a b c x ∧ (domainComparison Plane).lt (b,x) (a,x) ∧
    ¬ (domainComparison Plane).lt (c,x) (a,b)

private theorem lt_sq (a b c d : Plane) :
    (domainComparison Plane).lt (a,b) (c,d) ↔ distanceSq a b < distanceSq c d := by
  change dist _ _ < dist _ _ ↔ _
  rw [← sq_lt_sq₀ dist_nonneg dist_nonneg, euclidean_dist_sq, euclidean_dist_sq]

private theorem tied_sq (a b c d : Plane) :
    (domainComparison Plane).Congruent (a,b) (c,d) ↔ distanceSq a b = distanceSq c d := by
  rw [domain_congruent, ← sq_eq_sq₀ dist_nonneg dist_nonneg, euclidean_dist_sq, euclidean_dist_sq]

/-- Each hand stop is specified by ties to the fixed differences AK and KC.
Both ties use only creations present at that instant. -/
theorem hand_stop_exact (s : State) (phase : Phase) (x : Plane) :
    let a := inPlane s .left
    let b := inPlane s .right
    let c := inPlane s .corner
    let k := inPlane s .stopMark
    let near := match phase with | .nearLeft => a | .nearRight => c
    let far := match phase with | .nearLeft => c | .nearRight => a
    ((domainComparison Plane).Congruent (a,x) (near,k) ∧
      (domainComparison Plane).Congruent (b,x) (far,k)) ↔
      x = inPlane ⟨handRecord phase, s.reach⟩ .hand := by
  dsimp only
  rw [tied_sq, tied_sq, Subtype.ext_iff]
  cases phase
  case' nearLeft => convert Clock.unique_swap .nearRight [] x.val using 1
  case' nearRight => convert Clock.unique_swap .nearLeft [] x.val using 1
  all_goals norm_num [inPlane, positions, Clock.address, Address.coords, handRecord, Record.blank, Record.unit,
    Record.value, distanceSq, form, diff]

private theorem track_iff (s : State) (x : Plane) :
    WitnessTrack s x ↔ x.val.2 = 1 ∧ 1 ≤ x.val.1 := by
  have ab : inPlane s .left ≠ inPlane s .right := by
    simp [Subtype.ext_iff, inPlane, positions]
  by_cases corner : inPlane s .corner = x
  · subst x
    simp [WitnessTrack, lt_sq, distanceSq, form, diff, inPlane, positions]
  · rw [WitnessTrack, domainParallel_iff (generated_closed _) ab corner, lt_sq, lt_sq]
    simp [inPlane, positions, det, diff, distanceSq, form]
    constructor
    · rintro ⟨line, side, reach⟩
      have y : x.val.2 = 1 := by linarith
      refine ⟨y, ?_⟩
      rw [y] at side reach
      have pos : 0 < x.val.1 := by nlinarith
      by_contra! small
      nlinarith [mul_pos (sub_pos.mpr small) (by linarith : 0 < 1 + x.val.1)]
    · rintro ⟨y, reach⟩
      rw [y]
      refine ⟨by norm_num, by nlinarith, ?_⟩
      nlinarith [mul_nonneg (sub_nonneg.mpr reach) (by linarith : 0 ≤ x.val.1 + 1)]

theorem initial_on_track : WitnessTrack initial (inPlane initial .witness) := by
  simp [track_iff, inPlane, positions, initial]

/-- The frame fixes the starting end by CW tied to AB on the permitted side. -/
theorem witness_start_exact (x : Plane) :
    (WitnessTrack initial x ∧ (domainComparison Plane).Congruent (inPlane initial .corner, x)
      (inPlane initial .left, inPlane initial .right)) ↔ x = inPlane initial .witness := by
  rw [track_iff, tied_sq, Subtype.ext_iff]
  simp [inPlane, positions, initial, distanceSq, form, diff, Prod.ext_iff]
  constructor
  · rintro ⟨⟨y, lower⟩, size⟩
    rw [y] at size
    constructor
    · nlinarith [mul_self_nonneg (x.val.1 - 1)]
    · exact y
  · rintro ⟨hx, hy⟩
    norm_num [hx, hy]

theorem stays_on_track (s : State) (h : Record Unit) (start : WitnessTrack s (inPlane s .witness)) :
    WitnessTrack s (inPlane (followHand s h) .witness) := by
  simp [track_iff, inPlane, positions, reach_after] at start ⊢
  exact start.trans (le_add_of_nonneg_right (abs_nonneg _))

/-- Direction of variation of the actual difference from A to the hand.
These inequalities describe a leg in the proof and require no phase reading. -/
def HandLeg (move : Motion a b) (s t : State) : Prop :=
  let before := (inPlane s .left, inPlane s .hand)
  let after := (inPlane t .left, inPlane t .hand)
  match move with
  | .outward => ¬ (domainComparison Plane).lt after before
  | .returning => ¬ (domainComparison Plane).lt before after

private theorem hand_lt (s t : State) (hs : 0 < s.hand.value) (ht : 0 < t.hand.value) :
    (domainComparison Plane).lt (inPlane s .left, inPlane s .hand) (inPlane t .left, inPlane t .hand) ↔
      s.hand.value < t.hand.value := by
  rw [lt_sq]
  simp [inPlane, positions, distanceSq, form, diff,
    sq_lt_sq₀ (show (0 : ℝ) ≤ s.hand.value by exact_mod_cast hs.le)
      (show (0 : ℝ) ≤ t.hand.value by exact_mod_cast ht.le)]

/-- The equality of the same named pair's difference before and after a move. -/
def HoldsDifference (move : Motion a b) (s : State) (hand x g : Plane) : Prop :=
  (domainComparison Plane).Congruent (inPlane s .hand, inPlane s (heldPoint move))
    (hand, match move with | .outward => x | .returning => g)

/-- On the permitted track and with C the midpoint of W and G, preserving the
specified difference on a directed leg uniquely determines the new W anywhere
in the generated plane. The two copies of the held pair in this statement
express invariance across the motion. They are positions in the proof. -/
theorem held_difference_exact (move : Motion a b) (s : State) (h : Record Unit)
    (valid : Valid s) (inside : 0 < h.value ∧ h.value < 1)
    (start : WitnessTrack s (inPlane s .witness))
    (leg : HandLeg move s ⟨h, s.reach⟩)
    (x g : Plane) (track : WitnessTrack s x) (mirror : Mid x (inPlane s .corner) g) :
    HoldsDifference move s (inPlane ⟨h, s.reach⟩ .hand) x g ↔
      x = inPlane (followHand s h) .witness := by
  obtain ⟨xy, lower⟩ := (track_iff s x).mp track
  have oldReach : (1 : ℝ) ≤ s.reach.value := by simpa [track_iff, inPlane, positions] using start
  have gpos : g.val.1 = -x.val.1 ∧ g.val.2 = 1 := by
    rw [mid_iff] at mirror
    simp [inPlane, positions, directedPoint, along, diff, Prod.ext_iff, xy] at mirror
    constructor <;> linarith [mirror.1, mirror.2]
  obtain ⟨oldLow, oldHigh, _⟩ := valid
  obtain ⟨newLow, newHigh⟩ := inside
  have oldLeft : (0 : ℝ) < s.hand.value := by exact_mod_cast oldLow
  have oldRight : (s.hand.value : ℝ) < 1 := by exact_mod_cast oldHigh
  have newLeft : (0 : ℝ) < h.value := by exact_mod_cast newLow
  have newRight : (h.value : ℝ) < 1 := by exact_mod_cast newHigh
  unfold HoldsDifference
  rw [tied_sq, Subtype.ext_iff]
  cases move
  all_goals simp only [HandLeg, hand_lt s ⟨h, s.reach⟩ oldLow newLow,
    hand_lt ⟨h, s.reach⟩ s newLow oldLow, not_lt] at leg
  all_goals simp only [heldPoint, inPlane, positions, Prod.ext_iff, Rat.cast_zero, Rat.cast_one,
    Rat.cast_neg, distanceSq, form, diff, reach_after, xy, gpos.1, gpos.2, and_true]
  case outward =>
    rw [abs_of_nonneg (sub_nonneg.mpr leg)]
    push_cast
    have distinct : 0 < (s.reach.value : ℝ) - s.hand.value + (x.val.1 - h.value) + 1 := by
      linarith
    constructor
    · intro eq
      rcases mul_eq_zero.mp (show ((s.reach.value : ℝ) - s.hand.value - (x.val.1 - h.value)) *
          (s.reach.value - s.hand.value + (x.val.1 - h.value) + 1) = 0 by nlinarith) with h | h <;> linarith
    · intro eq
      rw [eq]
      ring
  case returning =>
    rw [abs_of_nonpos (sub_nonpos.mpr leg)]
    push_cast
    have distinct : 0 < (s.reach.value : ℝ) + s.hand.value + (x.val.1 + h.value) - 1 := by
      linarith
    constructor
    · intro eq
      rcases mul_eq_zero.mp (show ((s.reach.value : ℝ) + s.hand.value - (x.val.1 + h.value)) *
          (s.reach.value + s.hand.value + (x.val.1 + h.value) - 1) = 0 by nlinarith) with h | h <;> linarith
    · intro eq
      rw [eq]
      ring

/-- For each hand move the declared relations admit exactly one witness
position among all points of the generated plane. -/
theorem unique_witness_on_leg (move : Motion a b) (s : State) (h : Record Unit)
    (valid : Valid s) (inside : 0 < h.value ∧ h.value < 1)
    (start : WitnessTrack s (inPlane s .witness)) (leg : HandLeg move s ⟨h, s.reach⟩) :
    ∃! x : Plane, WitnessTrack s x ∧ ∃ g : Plane, Mid x (inPlane s .corner) g ∧
      HoldsDifference move s (inPlane ⟨h, s.reach⟩ .hand) x g := by
  let t := followHand s h
  have corner : inPlane t .corner = inPlane s .corner := by
    simp [inPlane, positions]
  have reflected := ((followers_exact t (inPlane t .follower) (inPlane t .reflected)).mpr ⟨rfl,rfl⟩).2
  rw [corner] at reflected
  have track := stays_on_track s h start
  have exactPos := held_difference_exact move s h valid inside start leg
  refine ⟨inPlane t .witness, ⟨track, inPlane t .reflected, reflected,
    (exactPos _ _ track reflected).mpr rfl⟩, ?_⟩
  rintro x ⟨onTrack, g, mid, held⟩
  exact (exactPos x g onTrack mid).mp held

end RelationalCrypto.Clock.Persistent
