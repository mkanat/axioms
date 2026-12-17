import ReasonProblem.Diagrams.ExchangingAGraph

/-! The rebuilt graph meets every clause of the actual sentence
of Choice, including the condition on all members of the graph. -/
namespace ReasonProblem.Diagrams.Reflection
open MembershipSyntax Current
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

namespace Target.Rearrangement
open FiniteProof Henkin SetProof

variable {U : Universe} [Fragment U]

namespace Exchange
variable (J : Exchange U)

def Valid (p : Formula Empty) := Holds Equal J.inside p Empty.elim

theorem choice (h : Full U) : J.Valid SetLanguage.choice := by
  intro a t
  obtain ⟨g,s⟩ := J.selects h a t
  obtain ⟨f,k⟩ := J.collectsGraph h s
  let ρ := place (place Empty.elim a) f
  refine ⟨f,?_,?_⟩
  · intro z m
    obtain ⟨x,u,y,⟨v,_⟩,e⟩ := (k z).mp m
    exact ⟨x,u,y,v,(J.orderedPair (place (place (place ρ z) x) y)
      (some (some none)) (some none) none).mpr e⟩
  intro x m
  obtain ⟨y,r,q⟩ := s x m
  refine ⟨y,r.1,?_,?_⟩
  · apply (J.application (place (place ρ x) y) (some (some none)) (some none) none).mpr
    exact (k _).mpr ⟨x,m,y,r,.refl _⟩
  intro z v
  have d := (J.application (place (place (place ρ x) y) z)
    (some (some (some none))) (some (some none)) none).mp v
  obtain ⟨b,_,l⟩ := (k (J.couple x z)).mp d
  exact q z (J.recognizes l)

end Exchange

end Target.Rearrangement

end ReasonProblem.Diagrams.Reflection
