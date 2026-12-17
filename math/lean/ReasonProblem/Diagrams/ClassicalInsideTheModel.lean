import ReasonProblem.Diagrams.RemovingClassicalCitations

/-! Every ordinary structure satisfying the written ZFC premises already
validates every cited classical instance. Only the existence of checked proofs
needs a case distinction in the external construction of a model. -/
namespace ReasonProblem.Diagrams.Reflection
open MembershipSyntax Current
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

namespace SetProof.Splits
open Check Completion Coding FiniteProof SetLanguage

open Henkin
variable {B : Candidate} {p : Statement} {V : Type}

theorem closedCases (e : Deduction.Equality B) (h : Ordinary B) : AcceptsPremises B :=
  fun q g => g.elim (h q) (fun k => conditional e h (inZFC q k))

theorem openCases (e : Deduction.Equality B) (h : Ordinary B)
    (q : Formula V) (s : Slots V) (a : V → B.D) :
    Holds B.eq B.mem q a ∨ ¬Holds B.eq B.mem q a := by
  obtain ⟨t,k,⟨d⟩⟩ := inSlots basics (entails (twoProofs basics.pair (cited ZFC.choice)) smallChoice) s q
  have l := combined h k
  exact d.sound B a e ((renamed B.eq B.mem t Empty.elim a Empty.elim (fun i => i.elim)).mpr l)

theorem consequence (k : Confirms p) : Consequence p :=
  fun _ e h => conditional e h ((citations _).mp k)

theorem allConsistent (e : Deduction.Equality B) (h : Ordinary B) : Consistent :=
  contradicts.mpr (fun k => conditional e h k)

theorem finiteEnough (h : FiniteOrdinary) : Consistent := by
  apply contradicts.mpr
  rintro ⟨p,t,⟨d⟩⟩
  obtain ⟨B,e,k⟩ := h p t
  exact d.sound B Empty.elim e k

theorem unprovable (p : Statement) (g : ProofCases) :
    ¬Confirms p ↔ ∃ B, Deduction.Equality B ∧ Ordinary B ∧ ¬B.Tests p :=
  ⟨fun n => ⟨_,(Specific.ask p).equality,Specific.all g n,Specific.deniedConclusion g n⟩,
    fun ⟨_,e,h,n⟩ k => n (consequence k _ e h)⟩

theorem completeness (g : ProofCases) (p : Statement) : Confirms p ↔ Consequence p :=
  ⟨consequence,fun k => (completeIn g p).mpr
    (fun B e h => k B e (fun q a => h q (.inl a)))⟩

theorem commonModel (g : ProofCases) : Consistent ↔ Ordinary singleModel :=
  ⟨Specific.fromConsistency g,allConsistent Completion.equality⟩

theorem anyModel (g : ProofCases) : Consistent ↔ ∃ B, Deduction.Equality B ∧ Ordinary B :=
  ⟨fun h => ⟨_,Completion.equality,Specific.fromConsistency g h⟩,
    fun ⟨_,e,h⟩ => allConsistent e h⟩

theorem compactness (g : ProofCases) : Consistent ↔ FiniteOrdinary :=
  ⟨fun h _ t => ⟨_,Completion.equality,combined (Specific.fromConsistency g h) t⟩,finiteEnough⟩

end SetProof.Splits

end ReasonProblem.Diagrams.Reflection
