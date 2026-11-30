import RelationalCrypto.Observer.Inspection
import RelationalSpace.Constructible.MarkArithmetic

/-! The two-state hand and the optional ruler illustration for inspection work.
Here each additional endpoint belongs to the ruler diagram. The persistent time
witness driven by this hand is defined in `Observer.PersistentWitness`. -/

open RelationalSpace

namespace RelationalCrypto.Clock

open RatioPlane

inductive Phase where
  | nearLeft | nearRight
  deriving DecidableEq

inductive Motion : Phase → Phase → Type where
  | outward : Motion .nearLeft .nearRight
  | returning : Motion .nearRight .nearLeft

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

end RelationalCrypto.Clock

namespace RelationalCrypto.EvaluationCost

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
    simp [runWithClock, run, ih, Clock.cycle, Clock.advance, List.map_append, List.append_assoc]

end RelationalCrypto.EvaluationCost
