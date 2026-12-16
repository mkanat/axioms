import ReasonSpace.Consequences.Decisions.Comparisons

/-! The Observer's instructions. All inputs are held labels or answers about
them. The model supplies drawings and indices only in the proofs. -/

noncomputable section
namespace RelationalTime.Clock
open ReasonSpace.Paper
open scoped Classical

variable {I : Type} [Fintype I]

def home (s : Laws I) (c h a : I) := s.M (atom c) (atom h) (atom a)

def away (s : Laws I) (c h a : I) := s.M (atom c) (atom h) (two h a)

def tied (s : Laws I) (c h a : I) := s.tie (atom h) (atom c) (atom a)

/-- Test an edge, not the continued presence of a tie. -/
def onReturn (before after : Laws I) (c h a : I) : Prop :=
  ¬ tied before c h a ∧ tied after c h a

/-- Start with C as the fallback. A repeated candidate requires no question. -/
def farthest (s : Laws I) (c : I) : List I → I
  | [] => c
  | x :: xs =>
    let y := farthest s c xs
    if x = c ∨ x = y then y
    else if y = c then x
    else if s.favors (atom c) (atom y) (atom x) then x else y

/-- Set aside the hand. Scan again without the tip for its predecessor. -/
def lastTwo (s : Laws I) (c h : I) (presented : List I) : I × I :=
  let fixed := presented.filter (· ≠ h)
  let tip := farthest s c fixed
  (farthest s c (fixed.filter (· ≠ tip)), tip)

/-- The two participants are selected before the new label is introduced. -/
def request (before after : Laws I) (c h a : I) (presented : List I) : Option (I × I) :=
  if onReturn before after c h a then some (lastTwo after c h presented) else none

def place (next : Laws (Option I)) (ends : I × I) : Prop :=
  next.M (atom (some ends.1)) (atom (some ends.2)) (atom none)

end RelationalTime.Clock
