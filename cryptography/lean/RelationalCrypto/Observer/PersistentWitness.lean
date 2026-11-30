import RelationalCrypto.Observer.Clock

/-! The moving creations and the pair whose difference stays fixed on each
leg of the oscillator in §4.1. Mark records present configurations for the
consistency proof. -/

open RelationalSpace

namespace RelationalCrypto.Clock.Persistent
open RatioPlane

inductive Point where
  | left | right | corner | stopMark | hand | witness | follower | reflected
  deriving DecidableEq

structure State where
  hand : Record Unit
  reach : Record Unit

/-- Initially the directed difference from the corner to the witness copies
the base. The same hand as in §4.1 starts near the left vertex. -/
def initial : State := ⟨handRecord .nearLeft, .unit ()⟩

/-- On each directed leg hold the difference from the hand to this creation
fixed. The reflected creation always has the corner as its midpoint with W. -/
def heldPoint : Motion a b → Point
  | .outward => .witness
  | .returning => .reflected

/-- The follower stays between the corner and the witness with tied arms. -/
def address (s : State) : Point → Address Unit
  | .left => (.blank (), .blank ())
  | .right => (.unit (), .blank ())
  | .corner => (.blank (), .unit ())
  | .stopMark => (.blank (), handRecord .nearLeft)
  | .hand => (s.hand, .blank ())
  | .witness => (s.reach, .unit ())
  | .follower =>
    let unit := Record.unit ()
    (s.reach.mul (unit.add unit).inv, unit)
  | .reflected => (s.reach.neg, .unit ())

def difference (s : State) (p : Point × Point) :=
  separationRecord (address s p.1) (address s p.2)

end RelationalCrypto.Clock.Persistent
