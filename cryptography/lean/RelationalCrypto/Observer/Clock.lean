import RelationalCrypto.Observer.RatioPlane

/-! The §5.1 clock in the public equilateral frame. The hand is one persistent
creation. The third frame vertex is the origin of a witness ray parallel to the
base. Each return move adds one fresh endpoint to that ray. -/

namespace RelationalCrypto.Clock

open RatioPlane

inductive Phase where
  | nearLeft | nearRight
  deriving DecidableEq

inductive Motion : Phase → Phase → Type where
  | outward : Motion .nearLeft .nearRight
  | returning : Motion .nearRight .nearLeft

/-- The coupling receives a directed move. It never asks the phase question. -/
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
    old p ≠ .witness (Ruler.tip (cycle marks)) := by cases p <;> simp [old, cycle, advance, Ruler.tip]

theorem old_address (phase : Phase) (marks : List Unit) (p : Point marks) :
    address phase (() :: marks) (old p) = address phase marks p := by cases p <;> rfl

end RelationalCrypto.Clock
