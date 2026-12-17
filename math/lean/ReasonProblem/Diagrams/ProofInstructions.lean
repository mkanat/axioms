import ReasonProblem.Diagrams.ReadingSetFormulas

/-! The instructions correspond one for one to the rules of the membership
deduction. The only conversion of formula types checks both endpoint texts by
the comparison of writings. -/
namespace ReasonProblem.Diagrams.Reflection
open MembershipSyntax Current
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

namespace SetProof.Check
open Sign Henkin

inductive Step where
  | given | pass | absurd | both | left | right | introL | introR | casesOf | assumeThat | applyTo | more | general | specialize | exhibit | useOne | same | symm | trans | changeLeft | changeRight

def tag : Step → Sign
  | .given => (fork Ink.name Ink.name)
  | .pass => (fork Ink.name Ink.literal)
  | .absurd => (fork Ink.name Ink.pair)
  | .both => (fork Ink.name Ink.same)
  | .left => (fork Ink.name Ink.asks)
  | .right => (fork Ink.literal Ink.name)
  | .introL => (fork Ink.literal Ink.literal)
  | .introR => (fork Ink.literal Ink.pair)
  | .casesOf => (fork Ink.literal Ink.same)
  | .assumeThat => (fork Ink.literal Ink.asks)
  | .applyTo => (fork Ink.pair Ink.name)
  | .more => (fork Ink.pair Ink.literal)
  | .general => (fork Ink.pair Ink.pair)
  | .specialize => (fork Ink.pair Ink.same)
  | .exhibit => (fork Ink.pair Ink.asks)
  | .useOne => (fork Ink.same Ink.name)
  | .same => (fork Ink.same Ink.literal)
  | .symm => (fork Ink.same Ink.pair)
  | .trans => (fork Ink.same Ink.same)
  | .changeLeft => (fork Ink.same Ink.asks)
  | .changeRight => (fork Ink.asks Ink.name)

def decode : Sign → Option Step
  | (fork Ink.name Ink.name) => some .given
  | (fork Ink.name Ink.literal) => some .pass
  | (fork Ink.name Ink.pair) => some .absurd
  | (fork Ink.name Ink.same) => some .both
  | (fork Ink.name Ink.asks) => some .left
  | (fork Ink.literal Ink.name) => some .right
  | (fork Ink.literal Ink.literal) => some .introL
  | (fork Ink.literal Ink.pair) => some .introR
  | (fork Ink.literal Ink.same) => some .casesOf
  | (fork Ink.literal Ink.asks) => some .assumeThat
  | (fork Ink.pair Ink.name) => some .applyTo
  | (fork Ink.pair Ink.literal) => some .more
  | (fork Ink.pair Ink.pair) => some .general
  | (fork Ink.pair Ink.same) => some .specialize
  | (fork Ink.pair Ink.asks) => some .exhibit
  | (fork Ink.same Ink.name) => some .useOne
  | (fork Ink.same Ink.literal) => some .same
  | (fork Ink.same Ink.pair) => some .symm
  | (fork Ink.same Ink.same) => some .trans
  | (fork Ink.same Ink.asks) => some .changeLeft
  | (fork Ink.asks Ink.name) => some .changeRight
  | _ => none

theorem decoded (t : Step) : decode (tag t) = some t := by cases t <;> rfl

abbrev Reader := (V : Type) → Block V → (h p : Formula V) → Option (Deduction h p)

def fail : Reader := fun _ _ _ _ => none

variable {V : Type} {g q : Formula V}

def fit (s : Block V) (h p : Formula V) (d : Option (Deduction g q)) :
    Option (Deduction h p) :=
  match equal s g h with
  | .isFalse _ => none
  | .isTrue u =>
    match equal s q p with
    | .isFalse _ => none
    | .isTrue w => u ▸ w ▸ d

theorem fits (s : Block V) (d : Option (Deduction g q)) : fit s g q d = d := by
  unfold fit
  cases equal s g g with
  | isFalse h => exact (h rfl).elim
  | isTrue =>
    cases equal s q q with
    | isFalse k => exact (k rfl).elim
    | isTrue => rfl

end SetProof.Check

end ReasonProblem.Diagrams.Reflection
