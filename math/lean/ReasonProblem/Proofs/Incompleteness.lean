import ReasonProblem.Proofs.Program

/-! The search in the diagonal argument is now the actual numerical
test for provability of denials. No hypothesis of consistency, of
representability or of a sound external proof checker is supplied. -/
namespace ReasonProblem.Numbering
open Current Arithmetic Quantity CollectionOrderSyntax Written Script Selection
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

namespace Incompleteness
open ClassicalProof Describe.Question

def checker := denials formula.text
def number := index checker
def assertion := formula.sentence number
def sentence := Claim.deny assertion

theorem identifies (i : Count) :
    checker.Appears i ↔ Nonempty (PA (Claim.deny (formula.sentence i))) :=
  Numbering.exactly formula.text i

theorem fixed : occurs number ↔ Nonempty (PA sentence) :=
  (diagonal checker).trans (identifies number)

theorem result : Claim.trueAt noRoles absent sentence ∧
    ¬Nonempty (PA assertion) ∧ ¬Nonempty (PA sentence) :=
  gap checker identifies

theorem true_here : Claim.trueAt noRoles absent sentence := result.1
theorem unprovable : ¬Nonempty (PA sentence) := result.2.2

theorem irrefutable : ¬Nonempty (PA (Claim.deny sentence)) :=
  fun ⟨d⟩ => result.2.1 ⟨.apply (.remove _) d⟩

theorem independent :
    Claim.trueAt noRoles absent sentence ∧
    ¬Nonempty (PA sentence) ∧ ¬Nonempty (PA (Claim.deny sentence)) :=
  ⟨true_here,unprovable,irrefutable⟩

theorem direct :
    ¬Nonempty (TheoremOf sentence) ∧ ¬Nonempty (TheoremOf (Claim.deny sentence)) :=
  ⟨fun ⟨d⟩ => unprovable ⟨PA.ofBook d⟩,fun ⟨d⟩ => irrefutable ⟨PA.ofBook d⟩⟩

theorem no_inscription :
    (¬∃ w, (Parse.proof sentence w).isSome = true) ∧
    (¬∃ w, (Parse.proof (Claim.deny sentence) w).isSome = true) :=
  ⟨fun e => unprovable ((Parse.accepts _).mp e),
    fun e => irrefutable ((Parse.accepts _).mp e)⟩

end Incompleteness
end ReasonProblem.Numbering
