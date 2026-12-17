import ReasonProblem.Diagrams.ReturningToTheSameNames

/-! Protect the complete member list of every element of any
given old set. This covers even infinite sets of protected objects when
available in the starting model. -/
namespace ReasonProblem.Diagrams.Reflection
open MembershipSyntax Current
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

namespace Target.Rearrangement
open FiniteProof Henkin SetProof

open Candidate SetProof.Completion
variable {B : Candidate} {V : Type}

def Fault (B : Candidate) :=
  Deduction.Equality B ∧ (∀ p, Rest p → B.Tests p) ∧ ¬B.Tests SetLanguage.foundation ∧
    ∃ j, (∀ i, B.mem i j ↔ B.eq i j) ∧ ∀ i, B.mem i i ↔ B.eq i j

theorem oldFull (e : B.Sound) (h : Ordinary B) : Full (B.universeOf e) :=
  fun p t => (tested e p).mp (h p t)

theorem preserve (e : B.Sound) (d : Deduction.Equality B) (h : Ordinary B)
    (c : Obj (B.universeOf e)) :
    ∃ r : B.D → B.D → Prop, Fault ⟨B.D,B.eq,r⟩ ∧ Splits.Arbitrary ⟨B.D,B.eq,r⟩ ∧
      ∀ j, read e j ∈ᵛ c → ∀ i, r i j ↔ B.mem i j := by
  let U := B.universeOf e
  have f := oldFull e h
  let _ : Fragment U := f.fragment
  obtain ⟨a,t⟩ := inductiveSet (U := U)
  let b := combine a c
  let J := altered f b
  have l : J.Fixed a := fun _ m => protects f b _ (combineAt.mpr (.inl m))
  refine ⟨relation e J,⟨good e J d,fun p k => (readsAt e J p).mpr (J.keeps f t l p k),
    fun u => fails f b ((readsAt e J _).mp u),?_⟩,splits e J f,?_⟩
  · obtain ⟨j,v⟩ := represents e b
    have y (i : B.D) := (equalAt e i j).trans (eqEq (.refl _) v)
    exact ⟨j,fun i => (J.agree (.refl _) v).trans ((ownSingleton f).trans (y i).symm),
      fun i => (ownMember f).trans (y i).symm⟩
  intro j v i
  have k := protects f b _ (combineAt.mpr (.inr v))
  exact (memEq (.refl _) k).trans (memberAt e i j).symm

end Target.Rearrangement

end ReasonProblem.Diagrams.Reflection
