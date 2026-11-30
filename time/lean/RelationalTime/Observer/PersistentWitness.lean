import RelationalTime.Observer.Clock
import RelationalSpace.Comparison.Betweenness

/-! The moving creations and the relations that specify their motion (§3.2). -/

namespace RelationalTime.Clock.Persistent

inductive Point where
  | left | right | corner | stopMark | hand | witness | follower | reflected
  deriving DecidableEq

/-- On each directed leg hold the difference from the hand to this creation
fixed. The reflected creation always has the corner as its midpoint with W. -/
def heldPoint : Motion a b → Point
  | .outward => .witness
  | .returning => .reflected

/-- The middle creation lies between the ends and the two differences tie. -/
def Midpoint {P : Type*} (C : ObserverAxioms.Comparison P) (a x b : P) : Prop :=
  C.Between a x b ∧ C.Congruent (x, a) (x, b)

end RelationalTime.Clock.Persistent
