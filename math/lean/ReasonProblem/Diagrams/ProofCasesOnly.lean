import ReasonProblem.Diagrams.OrdinaryOnSigns

/-! For this reduction, one only needs cases on the existence of accepted
writings. For the forward direction about ordinary models, require truth of
precisely the classical premises used by the checker. -/
namespace ReasonProblem.Diagrams.Reflection
open MembershipSyntax Current
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

namespace SetProof.Completion
open Sign Check Coding
open FiniteProof hiding no

def AcceptsPremises (B : Henkin.Candidate) := ∀ p, assumptions p → B.Tests p

def CompleteIn (p : Statement) :=
  ∀ B, Deduction.Equality B → AcceptsPremises B → B.Tests p

theorem classicalIn (p : Statement) (k : Confirms p) : CompleteIn p :=
  fun _ e s => conditional e s ((verifiesZFC p).mp k)

theorem completeIn (g : ProofCases) (p : Statement) : Confirms p ↔ CompleteIn p := by
  refine ⟨classicalIn p,?_⟩
  intro h
  rcases g p with k|k
  · exact k
  exact (Specific.deniedConclusion g k (h _ (Specific.ask p).equality (Specific.source g k))).elim

theorem consistencyIn (g : ProofCases) : Consistent ↔ AcceptsPremises singleModel :=
  ⟨fun k => Specific.source g (safe.mp k),fun s =>
    safe.mpr (fun k => classicalIn .bot k _ equality s)⟩

def FiniteClassical :=
  ∀ p, Part assumptions p → ∃ B, Deduction.Equality B ∧ B.Tests p

theorem individually (g : ProofCases) : Consistent ↔ FiniteClassical := by
  constructor
  · exact fun h _ k => ⟨singleModel,equality,combined ((consistencyIn g).mp h) k⟩
  intro h
  apply finiteCheck.mpr
  rintro ⟨p,k,⟨d⟩⟩
  obtain ⟨B,e,t⟩ := h p k
  exact d.sound B Empty.elim e t

def SearchCases := ∀ f : Sign → Bool, (∃ w, f w = true) ∨ ¬∃ w, f w = true

theorem bySearch (g : SearchCases) : ProofCases :=
  fun p => g (check classical (closed p))

theorem byCases (em : Space.ClassicalCases) : SearchCases :=
  fun f => em (∃ w, f w = true)

end SetProof.Completion

end ReasonProblem.Diagrams.Reflection
