import ReasonProblem.Diagrams.TransferringAnAcceptingRun

/-! Apply the result to the tested fragment and to all
ZFC axioms. The equality relation of the proposed model need not be
computable, nor need its names be unique. -/
namespace ReasonProblem.Diagrams.Reflection
open MembershipSyntax Current
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

namespace Target.Evidence
open Sign Carrier SelfNames

variable {U : Universe} [Fragment U] {K : Carrier U}

namespace Machine

namespace Tape

open Henkin SetProof Completion

variable {B : Candidate}

theorem noDevice (h : B.Sound) (s : ∀ p, Tested p → B.Tests p)
    (f : Sign → B.D) (c : ∀ x, ∃ i, B.eq (f i) x) (M : Device) :
    ¬∀ i j, B.mem (f i) (f j) ↔ M.accepts i j :=
  fun t => obstruction h s f c M.program
    (fun i j => (t i j).trans (simulation M i j).symm)

theorem noZFC (e : Deduction.Equality B) (h : Ordinary B)
    (f : Sign → B.D) (c : ∀ x, ∃ i, B.eq (f i) x) (M : Device) :
    ¬∀ i j, B.mem (f i) (f j) ↔ M.accepts i j :=
  noDevice ⟨e.subst,h _ (.tested .ext)⟩ (fun p k => h p (.tested k)) f c M

theorem particular (g : ProofCases) (c : Check.Consistent) (M : Device) :
    ¬∀ i j, singleModel.mem i j ↔ M.accepts i j :=
  noZFC Completion.equality (Specific.fromConsistency g c)
    id (fun _ => ⟨_,Completion.equality.refl _⟩) M

end Tape

end Machine

end Target.Evidence

end ReasonProblem.Diagrams.Reflection
