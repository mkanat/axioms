import RelationalTime.Observer.Clock
import RelationalSpace.Constructible.CoordinateField
import RelationalSpace.Constructible.MarkedPlane

/-! The oscillator turns (§3.1) and a finite row of equally spaced creations. -/

open RelationalSpace

namespace RelationalTime.Clock
open RatioPlane

/-- Represent a return by a ruler extension. The direction is given by the move. -/
def advance : Motion a b → List Unit → List Unit
  | .outward, marks => marks
  | .returning, marks => () :: marks

def cycle (marks : List Unit) := advance .returning (advance .outward marks)

inductive Point (marks : List Unit) where
  | left | right | hand
  | witness (endpoint : Ruler.Point marks)
  deriving DecidableEq

/-- The equilateral tip doubles as the origin of the witness. -/
def seedLabel : equilateralSeed.Point → Point []
  | some (some ()) => .left
  | some none => .right
  | none => .witness (Ruler.origin [])

theorem initial_creations (p : Point []) : p = .hand ∨ ∃ a, seedLabel a = p := by
  cases p with
  | left => exact Or.inr ⟨some (some ()), rfl⟩
  | right => exact Or.inr ⟨some none, rfl⟩
  | hand => exact Or.inl rfl
  | witness endpoint => cases endpoint; exact Or.inr ⟨none, rfl⟩

/-- Select the two complementary subdivisions of the base by records of marks.
The only creation at the selected position is the hand. -/
def handRecord : Phase → Record Unit
  | .nearLeft => ⟨[()], [], (), [(), ()]⟩
  | .nearRight => ⟨[(), ()], [], (), [(), ()]⟩

def address (phase : Phase) (marks : List Unit) : Point marks → Address Unit
  | .left => (.blank (), .blank ())
  | .right => (.unit (), .blank ())
  | .hand => (handRecord phase, .blank ())
  | .witness p => (⟨Ruler.marks marks p, [], (), []⟩, .unit ())

def difference (phase : Phase) (marks : List Unit) (p : Point marks × Point marks) :=
  separationRecord (address phase marks p.1) (address phase marks p.2)

def readPhase (phase : Phase) (marks : List Unit) :=
  (difference phase marks (.left, .hand)).less (difference phase marks (.right, .hand))

def old {marks : List Unit} : Point marks → Point (() :: marks)
  | .left => .left
  | .right => .right
  | .hand => .hand
  | .witness p => .witness (some p)

theorem return_fresh {marks : List Unit} (p : Point marks) :
    old p ≠ .witness (Ruler.tip (cycle marks)) := by
  intro same
  cases p <;> cases same

theorem old_address (phase : Phase) (marks : List Unit) (p : Point marks) :
    address phase (() :: marks) (old p) = address phase marks p := by cases p <;> rfl

private def parameter : Phase → ℚ
  | .nearLeft => 1/3
  | .nearRight => 2/3

private def position (phase : Phase) (marks : List Unit) : Point marks → RatioPlane.Point
  | .left => (0,0)
  | .right => (1,0)
  | .hand => (parameter phase,0)
  | .witness p => (Ruler.index marks p,1)

private theorem address_spec (phase : Phase) (marks : List Unit) (p : Point marks) :
    (address phase marks p).coords = position phase marks p := by
  cases p <;> cases phase <;> simp [address, position, parameter, Address.coords, handRecord, Record.value, Record.unit, Record.blank, Ruler.index]
  all_goals norm_num

private theorem position_injective (phase : Phase) (marks : List Unit) :
    Function.Injective (position phase marks) := by
  intro p q h
  cases p <;> cases q <;> cases phase
  all_goals try rfl
  all_goals norm_num [position, parameter, Prod.ext_iff] at h
  all_goals exact congrArg Point.witness (Ruler.index_injective marks h)

/-- The mark decisions specify a coherent comparison at both phases, for any
number of witnessed questions. The hand has the same label in both stages. -/
def comparison (phase : Phase) (marks : List Unit) : Comparison (Point marks) :=
  let model := Creation.restrict RatioPlane.comparison ⟨position phase marks, position_injective phase marks⟩
  let d := difference phase marks
  Comparison.ofDecision (fun p q => (d p).less (d q)) model
    (fun p q => by
      change _ ↔ separation _ < separation _
      simp [d, difference, separationRecord_value, address_spec])
    (fun p q => decidable_of_iff ((d p).equal (d q) = true) (by
      simp [d, difference, Tied, ← le_antisymm_iff, and_comm]))

/-- Placing the hand preserves all rankings of the existing equilateral seed. -/
theorem initial_preserves (phase : Phase) (valid : equilateralSeed.Valid) :
    (comparison phase []).PreservesRanking (equilateralSeed.comparison valid) seedLabel := by
  have same (p : equilateralSeed.Point) : position phase [] (seedLabel p) = equilateralSeed.coords p := by
    change Option (Option Unit) at p
    rcases p with _ | (_ | u)
    all_goals try cases u
    all_goals simp only [seedLabel, position]
    all_goals decide +kernel
  intro a b c d
  change (difference _ _ _).less _ = true ↔ equilateralSeed.less _ _ = true
  rw [equilateralSeed.less_iff]
  change _ ↔ separation _ < separation _
  simp [difference, separationRecord_value, address_spec, same]

/-- Every fixed frame or ruler creation retains its position on either move. -/
theorem fixed_positions (phase next : Phase) (marks : List Unit) (p : Point marks) (fixed : p ≠ .hand) :
    address next marks p = address phase marks p := by cases p <;> simp_all [address]

theorem creation_preserves (phase : Phase) (marks : List Unit) :
    (comparison phase (() :: marks)).PreservesRanking (comparison phase marks) old := by
  intro a b c d
  change ((difference _ _ _).less _ = true) ↔ _
  simp only [difference, old_address]
  rfl

/-- The original frame is the ordered equilateral seed. Every later position
is in its generated plane, including all the created witness endpoints. -/
theorem in_generated_plane (phase : Phase) (marks : List Unit) (p : Point marks) :
    let r := (address phase marks p).coords
    ((r.1 : ℝ), (r.2 : ℝ)) ∈ Intersections.generated Intersections.Frame.seed.domain := by
  obtain ⟨K, _, domain, _⟩ := Intersections.generated_coordinate_field ∅
  rw [Set.union_empty] at domain
  rw [domain]
  exact ⟨SubfieldClass.ratCast_mem K _, SubfieldClass.ratCast_mem K _⟩

theorem phases_and_swapped_arms (marks : List Unit) :
    readPhase .nearLeft marks = true ∧ readPhase .nearRight marks = false ∧
    (difference .nearLeft marks (.left,.hand)).equal (difference .nearRight marks (.right,.hand)) = true ∧
    (difference .nearLeft marks (.right,.hand)).equal (difference .nearRight marks (.left,.hand)) = true := by
  simp only [readPhase, difference, address, handRecord]
  decide +kernel

/-- Both distances specify the unique mirror position, even among points of
the entire real plane. The coordinates interpret the observer's mark rule. -/
theorem unique_swap (phase : Phase) (marks : List Unit) (x : Intersections.Pair ℝ) :
    let here := (address phase marks .hand).coords
    let there := (address (match phase with | .nearLeft => .nearRight | .nearRight => .nearLeft) marks .hand).coords
    let pos : Intersections.Pair ℝ := (here.1, here.2)
    (Intersections.distanceSq (0,0) x = Intersections.distanceSq (1,0) pos ∧
     Intersections.distanceSq (1,0) x = Intersections.distanceSq (0,0) pos) ↔
      x = ((there.1 : ℝ), (there.2 : ℝ)) := by
  have unique (u v t : ℝ) (left : u^2 + u*v + v^2 = t^2)
      (right : (1-u)^2 - (1-u)*v + v^2 = (1-t)^2) : u = t ∧ v = 0 := by
    have axis : u = t - v/2 := by nlinarith only [left, right]
    rw [axis] at left
    have zero : v*v = 0 := by nlinarith only [left]
    have hv := mul_self_eq_zero.mp zero
    exact ⟨by linarith, hv⟩
  obtain ⟨u,v⟩ := x
  simp only [address_spec]
  cases phase <;>
    norm_num [position, parameter, Intersections.distanceSq, Intersections.form, Intersections.diff, Prod.ext_iff] <;>
    constructor
  · rintro ⟨h,k⟩
    apply unique <;> linarith only [h,k]
  · rintro ⟨rfl,rfl⟩; norm_num
  · rintro ⟨h,k⟩
    apply unique <;> linarith only [h,k]
  · rintro ⟨rfl,rfl⟩; norm_num

private def planePoint (phase : Phase) (marks : List Unit) (p : Point marks) :
    Intersections.generated Intersections.Frame.seed.domain := ⟨_, in_generated_plane phase marks p⟩

/-- In the whole generated plane, the previous tip lies on the segment from
the origin to the new tip. This includes the very first return move. -/
theorem witness_forward (marks : List Unit) :
    let locate := planePoint .nearLeft (cycle marks)
    (Intersections.domainComparison _).Between
      (locate (.witness (Ruler.origin (cycle marks))))
      (locate (old (.witness (Ruler.tip marks))))
      (locate (.witness (Ruler.tip (cycle marks)))) := by
  apply (Intersections.domain_between_iff (Intersections.generated_closed _) ..).mpr
  let n : ℝ := marks.length
  have nonneg : 0 ≤ n := Nat.cast_nonneg _
  have pos : 0 < n + 1 := by linarith
  refine ⟨n / (n+1), ⟨div_nonneg nonneg pos.le, (div_le_one pos).mpr (by linarith)⟩, ?_⟩
  rw [← Intersections.euclidean_directed]
  apply congrArg Intersections.euclidean
  simp only [planePoint, address_spec, old, position, Ruler.origin_index, Ruler.tip_index, cycle, advance]
  rw [show Ruler.index (() :: marks) (some (Ruler.tip marks)) = marks.length from Ruler.tip_index marks]
  push_cast
  simp [Intersections.directedPoint, Intersections.along, Intersections.diff,
    ← show n = (marks.length : ℝ) from rfl, List.length_cons, pos.ne']


theorem witness_step (marks : List Unit) :
    let before : Point marks := .witness (Ruler.tip marks)
    let after : Point (cycle marks) := .witness (Ruler.tip (cycle marks))
    (difference .nearLeft (cycle marks) (old before, after)).equal
      (difference .nearLeft (cycle marks) (.left, .right)) = true := by
  simp [difference, separationRecord_value, address_spec, position, Ruler.index, Ruler.tip, Ruler.marks,
    cycle, advance, old, separation, normSq]
  cases marks <;> simp [Ruler.marks]

/-- An allowed finite setup in the common plane can already hold the next
witness position. Any extension that preserves the old positions must reuse
that creation if it places a point there. This applies even at the first tick. -/
theorem occupied_next_endpoint (marks : List Unit) :
    let endpoint := (planePoint .nearLeft (cycle marks) (.witness (Ruler.tip (cycle marks)))).val
    ∃ (s : Intersections.Frame Unit) (occupied : s.Point),
      Intersections.Frame.Run Intersections.Frame.seed s ∧ s.pos occupied = endpoint ∧
      ∀ (t : Intersections.Frame Unit) (keep : s.Point → t.Point),
        (∀ a, t.pos (keep a) = s.pos a) → ∀ q, t.pos q = endpoint → q = keep occupied := by
  let endpoint := planePoint .nearLeft (cycle marks) (.witness (Ruler.tip (cycle marks)))
  obtain ⟨s, run, occupied, here⟩ :=
    (Intersections.Frame.reachable_iff Intersections.Frame.seed endpoint.val).mpr endpoint.property
  exact ⟨s, occupied, run, here, fun t keep old q atEndpoint =>
    t.unique (atEndpoint.trans ((old occupied).trans here).symm)⟩

end RelationalTime.Clock
