import ReasonProblem.Diagrams.InternalRewriting

/-! The six propositional axiom patterns and modus ponens. Double-negation
elimination uses the explicit classical case hypothesis of the countermodel
argument. -/
namespace ReasonProblem.Diagrams.Reflection
open MembershipSyntax Current
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

namespace Target

namespace Carrier
variable {U : Universe} [Fragment U] {K : Carrier U}

open Raw Raw.Build

variable {ρ δ : Obj U}

theorem arrowH (l : ρ ∈ᵛ K.names) (r : δ ∈ᵛ K.rows) {p q : K.Token} :
    K.Check (arrow p q) ρ δ ↔ (K.Check p ρ δ → K.Check q ρ δ) :=
  holdsArrow l r p.property q.property

theorem bothH (l : ρ ∈ᵛ K.names) (r : δ ∈ᵛ K.rows) {p q : K.Token} :
    K.Check (both p q) ρ δ ↔ K.Check p ρ δ ∧ K.Check q ρ δ :=
  holdsBoth l r p.property q.property

theorem noH (l : ρ ∈ᵛ K.names) (r : δ ∈ᵛ K.rows) {p : K.Token} :
    K.Check (no p) ρ δ ↔ ¬K.Check p ρ δ :=
  (arrowH l r).trans ⟨fun f u => absurdAt l r (f u),fun f u => (f u).elim⟩

theorem iffH (l : ρ ∈ᵛ K.names) (r : δ ∈ᵛ K.rows) {p q : K.Token} :
    K.Check (iffOf p q) ρ δ ↔ (K.Check p ρ δ ↔ K.Check q ρ δ) :=
  (bothH l r).trans ((and_congr (arrowH l r) (arrowH l r)).trans
    ⟨fun h => ⟨h.1,h.2⟩,fun h => ⟨h.mp,h.mpr⟩⟩)

theorem eachH (l : ρ ∈ᵛ K.names) (r : δ ∈ᵛ K.rows) {p : K.Token} :
    K.Check (allN p) ρ δ ↔ ∀ x, x ∈ᵛ K.signs → K.Check p (K.addN ρ x) δ :=
  holdsEach l r p.property

theorem everyH (l : ρ ∈ᵛ K.names) (r : δ ∈ᵛ K.rows) {p : K.Token} :
    K.Check (allP p) ρ δ ↔ ∀ x, x ∈ᵛ power K.signs → K.Check p ρ (K.addP δ x) :=
  holdsEvery l r p.property

theorem sameH (l : ρ ∈ᵛ K.names) (r : δ ∈ᵛ K.rows) {a b : K.Token} :
    K.Check (eqn a b) ρ δ ↔ K.val ρ a.val ≈ᵛ K.val ρ b.val :=
  holdsSame l r a.property b.property

theorem bitH (l : ρ ∈ᵛ K.names) (r : δ ∈ᵛ K.rows) {i a : K.Token} :
    K.Check (bit i a) ρ δ ↔ K.val ρ a.val ∈ᵛ pull δ i.val :=
  holdsBit l r i.property a.property

theorem inspectLogic (K : Carrier U) (em : Space.ClassicalCases) :
    Reflection.Closed K.alphabet logic K.records := by
  refine ⟨?_,?_,?_,?_,?_,?_,?_⟩
  · intro p q
    apply prove (p := arrow p (arrow q p))
    intro ρ δ l r
    exact (arrowH l r).mpr fun h => (arrowH l r).mpr fun _ => h
  · intro p q s
    apply prove (p := arrow (arrow p (arrow q s)) (arrow (arrow p q) (arrow p s)))
    intro ρ δ l r
    apply (arrowH l r).mpr
    intro f
    apply (arrowH l r).mpr
    intro g
    exact (arrowH l r).mpr fun h =>
      (arrowH l r).mp ((arrowH l r).mp f h) ((arrowH l r).mp g h)
  · intro p q
    apply prove (p := arrow p (arrow q (both p q)))
    intro ρ δ l r
    exact (arrowH l r).mpr fun h => (arrowH l r).mpr fun k => (bothH l r).mpr ⟨h,k⟩
  · intro p q
    apply prove (p := arrow (both p q) p)
    intro ρ δ l r
    exact (arrowH l r).mpr fun h => ((bothH l r).mp h).1
  · intro p q
    apply prove (p := arrow (both p q) q)
    intro ρ δ l r
    exact (arrowH l r).mpr fun h => ((bothH l r).mp h).2
  · intro p
    apply prove (p := arrow (no (no p)) p)
    intro ρ δ l r
    apply (arrowH l r).mpr
    intro h
    exact (em _).resolve_right fun n => (noH l r).mp h ((noH l r).mpr n)
  intro p q f h
  apply prove (p := q)
  intro ρ δ l r
  exact (arrowH l r).mp (proofAt (p := arrow p q) f l r) (proofAt (p := p) h l r)

end Carrier

end Target

end ReasonProblem.Diagrams.Reflection
