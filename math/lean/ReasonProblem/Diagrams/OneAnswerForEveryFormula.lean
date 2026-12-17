import ReasonProblem.Diagrams.ReadingTheLimitingRelation

/-! Under the two explicit conditions, every question on
every formula settles at the ordinary truth value of that formula. Use
of the cases about finite proofs is localized to getting actual witnesses. -/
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

def SaysAt (P : Prop) (b : Bool) := (b = true ↔ P)

theorem ordinaryAt (d : ProofCases) (g : Consistent) (p : Formula V) (f : V → Sign) :
    (question (rename p f)).Settles true ↔ Holds singleModel.eq singleModel.mem p f :=
  (actual d g _).symm.trans (Specific.trueAt d (safe.mp g) p f)

theorem reports (d : ProofCases) (g : Consistent) (p : Formula V) (f : V → Sign) :
    ∃ b, (question (rename p f)).Settles b ∧
      SaysAt (Holds singleModel.eq singleModel.mem p f) b := by
  obtain ⟨b,h,_⟩ := (valid (rename p f)).eventually d
  have k := ordinaryAt d g p f
  exact ⟨b,h,fun e => k.mp (e ▸ h),fun v => h.unique (k.mpr v)⟩

theorem fixedAt (d : ProofCases) (g : Consistent) (p : Line) :
    ∃ b, (question p).Settles b ∧ SaysAt (Holds singleModel.eq singleModel.mem p id) b := by
  have k := reports d g p id
  rw [straight p id (fun _ => rfl)] at k
  exact k

theorem axiomAt (d : ProofCases) (g : Consistent) (p : Statement) (t : ZFC p) :
    (question (rename p Empty.elim)).Settles true :=
  (ordinaryAt d g p Empty.elim).mpr (Specific.fromConsistency d g p t)

end SetProof.Completion.Revision

end ReasonProblem.Diagrams.Reflection
