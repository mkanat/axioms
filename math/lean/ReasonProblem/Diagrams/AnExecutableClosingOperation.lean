import ReasonProblem.Diagrams.TheNamesInACondition

/-! Turn the finite bank into an actual substitution and
add a binder for every slot, including a spare slot for letters which do
not occur. This computes a closed target for the proof checker. -/
namespace ReasonProblem.Diagrams.Reflection
open MembershipSyntax Current
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

namespace SetProof.Completion.Revision
open Sign Check Coding Space Approximation
open Henkin (Block)
open FiniteProof hiding no

variable {V : Type}

def find : {V : Type} → Block V → (V → Sign) → Sign → Option V
  | _,.nil,_,_ => none
  | _,.more s,f,x =>
    match Patterns.isEqual x (f none) with
    | .isTrue _ => some none
    | .isFalse _ => (find s (fun i => f (some i)) x).map some

theorem retrieves (s : Block V) (f : V → Sign) (i : V) :
    ∃ j, find s f (f i) = some j ∧ f j = f i := by
  induction s with
  | nil => exact i.elim
  | more s k =>
    rw [find]
    cases Patterns.isEqual (f i) (f none) with
    | isTrue e => exact ⟨none,rfl,e.symm⟩
    | isFalse n =>
      cases i with
      | none => exact (n rfl).elim
      | some i =>
        obtain ⟨j,t,e⟩ := k (fun i => f (some i)) i
        exact ⟨some j,congrArg (Option.map some) t,e⟩

def letters (p : Line) := bank (names p id)
def variableAt (p : Line) := find (letters p).slots (letters p).atSlot
def letterAt (p : Line) := place (letters p).atSlot tip

theorem restores (p : Line) : rename (rename p (variableAt p)) (letterAt p) = p := by
  apply (sequential p (variableAt p) (letterAt p)
    (fun i => letterAt p (variableAt p i)) (fun _ => rfl)).trans
  apply onFree
  intro i t
  obtain ⟨j,e⟩ := has (listed p id i t)
  change (letters p).atSlot j = i at e
  obtain ⟨z,l,b⟩ := retrieves (letters p).slots (letters p).atSlot j
  unfold variableAt
  rw [← e,l]
  exact b

def bindAll : {V : Type} → Block V → Formula V → Statement
  | _,.nil,p => p
  | _,.more s,p => bindAll s (.all p)

def rejection (p : Line) :=
  bindAll (.more (letters p).slots) (SetLanguage.deny (rename p (variableAt p)))

end SetProof.Completion.Revision

end ReasonProblem.Diagrams.Reflection
