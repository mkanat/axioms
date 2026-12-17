import ReasonProblem.Diagrams.BothSchemesAfterAnExchange

/-! Read the three formulas for unordered pairs, ordered pairs,
and applying a graph, under any exchange including the identity. -/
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

variable {V : Type}

def unchanged (U : Universe) : Exchange U := ⟨id,fun _ => .refl _,fun a => a⟩

theorem paired (ρ : V → Obj U) (p x y : V) :
    Holds Equal J.inside (SetLanguage.paired p x y) ρ ↔ ρ p ≈ᵛ J.two (ρ x) (ρ y) := by
  refine ⟨fun h => J.extension fun z => (Iff.intro (h z).1 (h z).2).trans J.twoAt.symm,?_⟩
  intro e z
  have t := (J.agree (.refl z) e).trans J.twoAt
  exact ⟨t.mp,t.mpr⟩

theorem orderedPair (ρ : V → Obj U) (p x y : V) :
    Holds Equal J.inside (SetLanguage.ordered p x y) ρ ↔ ρ p ≈ᵛ J.couple (ρ x) (ρ y) := by
  have l (a b : Obj U) := J.paired (place (place ρ a) b)
    (some none) (some (some x)) (some (some x))
  have r (a b : Obj U) := J.paired (place (place ρ a) b)
    none (some (some x)) (some (some y))
  have s (a b : Obj U) := J.paired (place (place ρ a) b)
    (some (some p)) (some none) none
  constructor
  · rintro ⟨a,b,k,u,t⟩
    exact ((s a b).mp t).trans (J.twoEq ((l a b).mp k) ((r a b).mp u))
  intro e
  exact ⟨J.two (ρ x) (ρ x),J.two (ρ x) (ρ y),(l _ _).mpr (.refl _),
    (r _ _).mpr (.refl _),(s _ _).mpr e⟩

theorem application (ρ : V → Obj U) (g x y : V) :
    Holds Equal J.inside (SetLanguage.applies g x y) ρ ↔
      J.inside (J.couple (ρ x) (ρ y)) (ρ g) := by
  have t (v : Obj U) := J.orderedPair (place ρ v) none (some x) (some y)
  constructor
  · rintro ⟨v,m,k⟩
    exact (J.agree ((t v).mp k) (.refl _)).mp m
  intro m
  exact ⟨_,m,(t _).mpr (.refl _)⟩

theorem oldChoices (h : Full U) (a : Obj U) (s : ∀ x, x ∈ᵛ a → ∃ y, y ∈ᵛ x) :
    ∃ g, ∀ x, x ∈ᵛ a → ∃ y, y ∈ᵛ x ∧ Edge g x y ∧ ∀ z, Edge g x z → z ≈ᵛ y := by
  obtain ⟨g,_,k⟩ := h _ .choice a s
  refine ⟨g,fun x t => ?_⟩
  obtain ⟨y,m,u,e⟩ := k x t
  let ρ := place (place (place Empty.elim a) g) x
  have l := (unchanged U).application (place ρ y) (some (some none)) (some none) none
  refine ⟨y,m,l.mp u,fun z v => e z ?_⟩
  exact ((unchanged U).application (place (place ρ y) z)
    (some (some (some none))) (some (some none)) none).mpr v

end Exchange

end Target.Rearrangement

end ReasonProblem.Diagrams.Reflection
