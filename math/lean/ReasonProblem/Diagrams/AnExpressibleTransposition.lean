import ReasonProblem.Diagrams.TwoOldObjects

/-! The transposition is expressible and is its own inverse.
Equality here always means the equality of the model under test. -/
namespace ReasonProblem.Diagrams.Reflection
open MembershipSyntax Current
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

namespace Target.Rearrangement
open FiniteProof Henkin SetProof

variable {U : Universe}

namespace Switch
variable (S : Switch U) {x y : Obj U}

theorem symbolic : S.Changes x y ↔ y ≈ᵛ S.swap x := by
  refine ⟨fun k => (described k).symm,fun e => ?_⟩
  obtain ⟨z,t⟩ := (S.unique x).1
  exact (Relation.respects S.formula (.refl x) (e.trans (described t)).symm).mp t

theorem left (k : x ≈ᵛ S.l) : S.swap x ≈ᵛ S.r := (S.symbolic.mp (.inl ⟨k,.refl _⟩)).symm
theorem right (k : x ≈ᵛ S.r) : S.swap x ≈ᵛ S.l :=
  (S.symbolic.mp (.inr (.inl ⟨k,.refl _⟩))).symm
theorem fixed (l : ¬x ≈ᵛ S.l) (r : ¬x ≈ᵛ S.r) : S.swap x ≈ᵛ x :=
  (S.symbolic.mp (.inr (.inr ⟨⟨l,r⟩,.refl _⟩))).symm

theorem twice (x : Obj U) : S.swap (S.swap x) ≈ᵛ x := by
  rcases S.full.eqCases x S.l with l|l
  · exact (S.right (S.left l)).trans l.symm
  rcases S.full.eqCases x S.r with r|r
  · exact (S.left (S.right r)).trans r.symm
  have k := S.fixed l r
  exact (S.fixed (fun e => l (k.symm.trans e)) (fun e => r (k.symm.trans e))).trans k

def exchange : Exchange U where
  turn := S.swap
  again := S.twice
  term := fun h => (S.formula h.old (.here _)).change fun _ => S.symbolic

end Switch

end Target.Rearrangement

end ReasonProblem.Diagrams.Reflection
