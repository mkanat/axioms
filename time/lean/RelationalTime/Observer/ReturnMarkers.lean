import RelationalTime.Observer.PersistentWitness
import RelationalSpace.Constructible.Locus

/-! Axiom 7 rule for the oscillator. The marked points grow by one Axiom 2
creation on entry into the near stop. The existing frame, moving creations and
all earlier marks remain available. -/

namespace RelationalTime.Clock.ReturnMarkers

/-- The rule tests the tie between the two held differences named in §3.1. -/
def atStop (C : ObserverAxioms.Comparison Persistent.Point) : Bool :=
  DifferenceTest.answer C (.equal, (.left, .hand), (.left, .stopMark))

/-- The current tip lies between the corner and the fresh mark. The step from
the tip to the fresh mark copies the difference from the corner to the origin. -/
def NextMark {P : Type*} (D : ObserverAxioms.Comparison P) (corner origin tip fresh : P) : Prop :=
  D.Between corner tip fresh ∧ D.Congruent (tip, fresh) (corner, origin)

inductive Action where
  | stay
  | createMark

/-- The observer creates a fresh mark when the hand enters the near-stop tie. -/
def onHandChange (before after : ObserverAxioms.Comparison Persistent.Point) : Action :=
  if !atStop before && atStop after then .createMark else .stay

theorem same_stop_no_creation (before after : ObserverAxioms.Comparison Persistent.Point)
    (same : atStop before = atStop after) : onHandChange before after = .stay := by
  cases h : atStop after <;> simp [onHandChange, same, h]

/-- The reader knows the identities of the parts of the apparatus outside the
track. Axiom 3 suffices to discard them from the presented creations. -/
def trackCandidates {P : Type*} [DecidableEq P] (offTrack presented : List P) : List P :=
  presented.filter fun p => decide (p ∉ offTrack)

/-- Read a collection of held creations in any presentation order. Inputs to
the reader are the origin, the presented points, and the current comparison. -/
def readLatest {P : Type*} (C : ObserverAxioms.Comparison P) (origin : P) : List P → P
  | [] => origin
  | p :: ps =>
    let best := readLatest C origin ps
    if DifferenceTest.answer C (.less, (origin, best), (origin, p)) then p else best

/-- On entry, find the tip among the presented creations and request the space
paper's intersection of the frame line with a circle of radius CA at that tip. -/
def markOnEntry {P : Type} [DecidableEq P] (before after : ObserverAxioms.Comparison Persistent.Point)
    (current : ObserverAxioms.Comparison P) (corner origin : P) (offTrack presented : List P) :
    Option (RelationalSpace.Intersections.Locus P × RelationalSpace.Intersections.Locus P) :=
  match onHandChange before after with
  | .stay => none
  | .createMark =>
    let tip := readLatest current origin (trackCandidates offTrack presented)
    some (.line corner origin, .circle tip corner origin)

end RelationalTime.Clock.ReturnMarkers
