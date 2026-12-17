import ReasonProblem.Diagrams.ThePatternOutsideTheModel

/-! List the letters in an open membership formula. A bound
letter may contribute an unused blank. The only requirement is that the
list cover every free occurrence. -/
namespace ReasonProblem.Diagrams.Reflection
open MembershipSyntax Current
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

namespace SetProof.Completion.Revision
open Sign Check Coding Henkin Space Approximation
open FiniteProof hiding no

variable {V : Type}

def names : {V : Type} → Formula V → (V → Sign) → Sign
  | _,.equal i j,f | _,.member i j,f => fork (f i) (fork (f j) tip)
  | _,.bot,_ => tip
  | _,.and p q,f | _,.or p q,f | _,.imp p q,f => Patterns.join (names p f) (names q f)
  | _,.all p,f | _,.ex p,f => names p (place f tip)

theorem listed (p : Formula V) (f : V → Sign) (i : V) (t : Occurs p i) :
    Listed (names p f) (f i) := by
  induction p with
  | equal a b | member a b =>
    rcases t with rfl|rfl
    · exact .here _ _
    exact .more _ (.here _ _)
  | bot => exact False.elim t
  | and _ _ l r | or _ _ l r | imp _ _ l r =>
    exact Patterns.joined.mpr (Or.imp (l f i) (r f i) t)
  | all _ k | ex _ k => exact k (place f tip) (some i) t

structure Bank where
  V : Type
  slots : Block V
  atSlot : V → Sign

def bank : Sign → Bank
  | tip => ⟨Empty,.nil,Empty.elim⟩
  | fork i s => ⟨Option (bank s).V,.more (bank s).slots,place (bank s).atSlot i⟩

theorem has {i s : Sign} (k : Listed s i) : ∃ j, (bank s).atSlot j = i := by
  induction k with
  | here => exact ⟨none,rfl⟩
  | more _ _ h =>
    obtain ⟨j,e⟩ := h
    exact ⟨some j,e⟩

end SetProof.Completion.Revision

end ReasonProblem.Diagrams.Reflection
