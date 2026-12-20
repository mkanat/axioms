import ReasonSpace.Language.Comparisons

/-! The Observer's instructions. All inputs are held labels or answers about
them. The model supplies drawings and indices only in the proofs. -/

noncomputable section
namespace RelationalTime.Clock
open ReasonSpace ReasonSpace.Paper Term
open scoped Classical

variable {I : Type}

def tie (r : Answers I) (p x y : Term I) := r p x y ∧ r p y x

def mid (r : Answers I) (x t y : Term I) := tie r t x y ∧ tie r x t (joint x y)

def home (s : Answers I) (c h a : I) := mid s (point c) (point h) (point a)

def away (s : Answers I) (c h a : I) := mid s (point c) (point h) (joint (point h) (point a))

def tied (s : Answers I) (c h a : I) := tie s (point h) (point c) (point a)

/-- Test an edge, not the continued presence of a tie. -/
def onReturn (before after : Answers I) (c h a : I) : Prop :=
  ¬ tied before c h a ∧ tied after c h a

/-- Start with C as the fallback. A repeated candidate requires no question. -/
def farthest (s : Answers I) (c : I) : List I → I
  | [] => c
  | x :: xs =>
    let y := farthest s c xs
    if x = c ∨ x = y then y
    else if y = c then x
    else if s (point c) (point y) (point x) ∧ ¬s (point c) (point x) (point y) then x else y

/-- Set aside the hand. Scan again without the tip for its predecessor. -/
def lastTwo (s : Answers I) (c h : I) (presented : List I) : I × I :=
  let fixed := presented.filter (· ≠ h)
  let tip := farthest s c fixed
  (farthest s c (fixed.filter (· ≠ tip)), tip)

/-- The two participants are selected before the new label is introduced. -/
def request (before after : Answers I) (c h a : I) (presented : List I) : Option (I × I) :=
  if onReturn before after c h a then some (lastTwo after c h presented) else none

def place (next : Answers (Option I)) (ends : I × I) : Prop :=
  mid next (point (some ends.1)) (point (some ends.2)) (point none)

end RelationalTime.Clock
