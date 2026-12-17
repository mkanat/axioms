import ReasonProblem.Diagrams.ACommonReading

/-! An exact completeness result for the checker using a variable conclusion
for falsity. The construction supplies one specific interpretation for each
target and one for all of ZFC under the finite consistency condition. -/
namespace ReasonProblem.Diagrams.Reflection
open MembershipSyntax Current
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

namespace SetProof.Completion
open Sign Check Coding
open FiniteProof hiding no

open Henkin

def Relative (R : Prop) (B : Candidate) := ∀ p, ZFC p → Reads R B p
def Ordinary (B : Candidate) := ∀ p, ZFC p → B.Tests p

variable {p : Statement} {B : Candidate} {R : Prop}

theorem soundRelative (e : Deduction.Equality B) (s : Relative R B) (h : Confirms p) :
    Reads R B p :=
  preserves e (F := assumptions) (fun a g =>
    g.elim (s a) (fun k => casesHold R B k Empty.elim)) ((verifiesZFC p).mp h)

def test (p : Statement) (R : Prop) : Task := ⟨assumptions,p,R⟩

theorem ready (k : Confirms p → R) : (test p R).Ready :=
  ⟨zfcBasis,fun h => k ((verifiesZFC p).mpr h)⟩

theorem allOfZFC (k : Confirms p → R) : Relative R (test p R).model :=
  fun q h => Task.satisfies (ready k) q (.inl h)

theorem relativeComplete (p : Statement) :
    Confirms p ↔ ∀ (R : Prop) (B : Candidate), Deduction.Equality B → Relative R B → Reads R B p := by
  refine ⟨fun h _ _ e s => soundRelative e s h,?_⟩
  intro g
  let T := test p (Confirms p)
  have r : T.Ready := ready id
  exact (Task.returns r).mp (g _ T.model T.equality (allOfZFC id))

theorem counter (p : Statement) :
    ¬Confirms p ↔ ∃ B : Candidate, Deduction.Equality B ∧ Relative False B ∧ ¬Reads False B p := by
  constructor
  · intro n
    let T := test p False
    exact ⟨T.model,T.equality,allOfZFC n,(Task.returns (ready n)).mp⟩
  rintro ⟨B,e,s,n⟩ h
  exact n (soundRelative e s h)

def singleModel := (test .bot False).model

theorem safe : Consistent ↔ ¬Confirms .bot :=
  finiteCheck.trans (not_congr (verifiesZFC _)).symm

theorem equality : Deduction.Equality singleModel := (test .bot False).equality

theorem oneReading : Consistent ↔ Relative False singleModel :=
  ⟨fun k => allOfZFC (safe.mp k),fun s => safe.mpr (fun k => soundRelative equality s k)⟩

theorem possible : Consistent ↔ ∃ B, Deduction.Equality B ∧ Relative False B :=
  ⟨fun k => ⟨singleModel,equality,oneReading.mp k⟩,
    fun ⟨_,e,s⟩ => safe.mpr (fun k => soundRelative e s k)⟩

end SetProof.Completion

end ReasonProblem.Diagrams.Reflection
