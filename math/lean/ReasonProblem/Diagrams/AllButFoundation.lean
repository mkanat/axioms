import ReasonProblem.Diagrams.ChoiceAfterAnExchange

/-! Preservation of all the other sentences. For Infinity, require
only that the exchange fix the members of one old inductive set. -/
namespace ReasonProblem.Diagrams.Reflection
open MembershipSyntax Current
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

namespace Target.Rearrangement
open FiniteProof Henkin SetProof

inductive Rest : Formula Empty → Prop where
  | tested {p} : Tested p → Rest p
  | replace {p} : Closure (@Rep) p → Rest p
  | choice : Rest SetLanguage.choice

theorem Rest.full {p} (k : Rest p) : ZFC p := by
  cases k with
  | tested u => exact .tested u
  | replace u => exact .replace u
  | choice => exact .choice

variable {U : Universe} [Fragment U]

namespace Exchange
variable (J : Exchange U)

def Fixed (a : Obj U) := ∀ x, x ∈ᵛ a → J.turn x ≈ᵛ x

theorem infinity {a : Obj U} (u : Inductive a) (f : J.Fixed a) :
    J.Valid SetLanguage.infinity := by
  refine ⟨J.turn a,⟨empty,J.back.mpr u.1,?_⟩,?_⟩
  · exact fun _ m => nothing (Mem.right m (f _ u.1))
  intro x m
  have t := J.back.mp m
  have k := u.2 _ t
  refine ⟨successor x,J.back.mpr k,fun z => ?_⟩
  have l := (memEq (.refl z) (f _ k)).trans (successorAt.trans
    (or_congr (memEq (.refl _) (f _ t).symm) Iff.rfl))
  exact ⟨l.mp,l.mpr⟩

theorem keeps (h : Full U) {a : Obj U} (u : Inductive a) (f : J.Fixed a) :
    ∀ p, Rest p → J.Valid p := by
  intro p k
  cases k with
  | choice => exact J.choice h
  | replace v => exact J.replaces h v _
  | tested v =>
    cases v with
    | ext => exact fun _ _ g => J.extension fun x => ⟨(g x).1,(g x).2⟩
    | empty => exact ⟨J.turn empty,fun _ m => nothing (J.back.mp m)⟩
    | pair =>
      exact fun x y => ⟨J.two x y,fun _ => ⟨J.twoAt.mp,J.twoAt.mpr⟩⟩
    | power =>
      exact fun x => ⟨J.subsets h x,fun _ => ⟨(J.subsetsAt h).mp,(J.subsetsAt h).mpr⟩⟩
    | union =>
      exact fun x => ⟨J.join h x,fun _ => ⟨(J.joinAt h).mp,(J.joinAt h).mpr⟩⟩
    | infinity => exact J.infinity u f
    | separate t => exact J.separates t _

end Exchange

end Target.Rearrangement

end ReasonProblem.Diagrams.Reflection
