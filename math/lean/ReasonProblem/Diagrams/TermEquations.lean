import ReasonProblem.Diagrams.EvaluatingTerms

/-! The recursion table gives the three defining equations of term evaluation.
The proof uses the interpreted equality of signs. -/
namespace ReasonProblem.Diagrams.Reflection
open MembershipSyntax Current
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

namespace Target

namespace Carrier
variable {U : Universe} [Fragment U] {K : Carrier U}

/- Tags are built by successively adding one bracket on the right. -/
def sameDepth : Sign → Sign → Prop
  | .tip,.tip => True
  | .fork _ a,.fork _ b => sameDepth a b
  | _,_ => False

theorem equalDepth {s t : Sign} (e : s = t) : sameDepth s t := by
  cases e
  induction s with
  | tip => exact trivial
  | fork _ _ _ r => exact r

variable {ρ s x y : Obj U}

theorem valSpec (i : ρ ∈ᵛ K.names) (j : s ∈ᵛ K.signs) (m : x ∈ᵛ K.bounds)
    (h : ∀ t, t ∈ᵛ K.labels → (K.Valuation s K.evaluate.table ρ t ↔ t ∈ᵛ x)) :
    K.val ρ s ≈ᵛ x := by
  apply ext
  intro t
  have q (u : t ∈ᵛ K.labels) := (valAt i j u).trans (h t u)
  exact ⟨fun k => (q (readAt.mp k).1).mp k,fun k => (q (powerAt.mp m _ k)).mpr k⟩

theorem valLetter (i : ρ ∈ᵛ K.names) (j : x ∈ᵛ K.signs) :
    K.val ρ (K.tag Ink.name x) ≈ᵛ pull ρ x := by
  apply valSpec i (tagged _ j) (bounded (applyIn i j))
  intro t _
  apply omitRight
  · exact oneAt j ((Term.param _).mem ((Term.param _).pull (.here _)))
  exact denyBoth (wrongOne j (by intro e; exact equalDepth e)) (wrongTwo j (by intro e; exact equalDepth e))

theorem valQuote (i : ρ ∈ᵛ K.names) (j : x ∈ᵛ K.signs) :
    K.val ρ (K.tag Ink.literal x) ≈ᵛ x := by
  apply valSpec i (tagged _ j) (bounded j)
  intro t _
  apply omitLeft (wrongOne j (by intro e; exact equalDepth e))
  apply omitRight _ (wrongTwo j (by intro e; exact equalDepth e))
  exact oneAt j ((Term.param _).mem (.here _))

theorem valPair (i : ρ ∈ᵛ K.names) (l : x ∈ᵛ K.signs) (r : y ∈ᵛ K.signs) :
    K.val ρ (K.two Ink.pair x y) ≈ᵛ K.bracket (K.val ρ x) (K.val ρ y) := by
  apply valSpec i (twoIn _ l r) (K.bracketIn _ _)
  intro t _
  apply omitLeft (wrongOne (joined l r) (by intro e; exact equalDepth e))
  apply omitLeft (wrongOne (joined l r) (by intro e; exact equalDepth e))
  apply twoAt l r
  intro C a b f h
  exact (Term.param _).mem
    (K.bracketTerm (K.valTerm (.param _) f) (K.valTerm (.param _) h))

end Carrier

end Target

end ReasonProblem.Diagrams.Reflection
