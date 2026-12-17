import ReasonProblem.Diagrams.ClassicalInsideTheModel

/-! For every closed sentence give an actual certificate for the case split.
The list cites exactly Empty Set, Pairing, Extensionality, Choice and one
universally closed instance of Separation. There is no classical instruction.
-/
namespace ReasonProblem.Diagrams.Reflection
open MembershipSyntax Current
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

namespace SetProof.Splits
open Check Completion Coding FiniteProof SetLanguage

open Sign Henkin

def five (p : Statement) :=
  Formula.and (.and emptySet SetLanguage.pairing)
    (.and SetLanguage.extensionality (.and SetLanguage.choice (demand p)))

def direct (p : Statement) : Deduction (five p) (splitOn p) := by
  have k : Deduction (five p) (.and SetLanguage.pairing SetLanguage.choice) :=
    .both (.right (.left .given)) (.left (.right (.right .given)))
  apply decideWith _ (.pass (.left .given) emptyPair)
  exact ⟨.left (.right .given),.right (.left .given),.pass k smallChoice,.right (.right (.right .given))⟩

def cite (i : Sign) := fork tip (fork tip i)

def citeSeparation (p : Statement) := fork tip (fork Ink.literal
  (fork Ink.literal (fork tip (Check.text (.more (.more .nil)) (condition p)))))

def citeFive (p : Statement) :=
  fork (fork (cite Ink.literal) (cite Ink.pair))
    (fork (cite Ink.name) (fork (cite Ink.each) (citeSeparation p)))

theorem readLast (p : Statement) : premises axioms (citeSeparation p) = some (demand p) := by
  change ((parse (.more (.more .nil)) (Check.text (.more (.more .nil)) (condition p))).map
    SetLanguage.separation).map Formula.all = _
  rw [parsed,oneScheme]
  rfl

theorem readFive (p : Statement) : premises axioms (citeFive p) = some (five p) := by
  change two Formula.and (some (.and emptySet SetLanguage.pairing))
    (two Formula.and (some SetLanguage.extensionality)
      (two Formula.and (some SetLanguage.choice) (premises axioms (citeSeparation p)))) = _
  rw [readLast]
  rfl

def caseProof (p : Statement) := issue (citeFive p) (direct p)

theorem passes (p : Statement) :
    check axioms (closed (splitOn p)) (caseProof p) = true :=
  checked (readFive p) (direct p)

end SetProof.Splits

end ReasonProblem.Diagrams.Reflection
