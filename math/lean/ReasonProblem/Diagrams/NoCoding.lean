import ReasonProblem.Diagrams.NumeralSyntax

/-! Definable domain and incidence suffice. The numeral test itself is a source
formula. The conclusion uses no uniform sequence of names and no classical case
hypothesis. -/
namespace ReasonProblem.Diagrams.Coding
open MembershipSyntax Current
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

open Quantity CollectionOrderSyntax
namespace Codes
variable {O V D I : Type} {E M : D → D → Prop} {F : Frame E M O I}
    (A : Codes F V) (ops : Numerals F.source)

theorem query_iff (s : Bit) (n : Count) :
    Eval F.source (A.query ops).text (place Empty.elim n) (place A.params s) ↔
      A.Trace s n := by
  apply ((A.query ops).reads _ _).trans
  change (∃ w, ((∃ i, i = zero ∧ ∃ z, Row w i z ∧ A.isZero z) ∧
    (∀ i, i <ₙ n → ∃ j, j = next i ∧ ∃ u v, Row w i u ∧ Row w j v ∧ A.isNext u v)) ∧
      ∃ t, Row w n t ∧ A.mem t s) ↔ _
  constructor
  · rintro ⟨w,⟨⟨_,rfl,h⟩,g⟩,t⟩
    refine ⟨w,⟨h,fun i k => ?_⟩,t⟩
    obtain ⟨_,rfl,e⟩ := g i k
    exact e
  rintro ⟨w,⟨h,g⟩,t⟩
  exact ⟨w,⟨⟨zero,rfl,h⟩,fun i k => ⟨next i,rfl,g i k⟩⟩,t⟩

def presentation (o : Ordinals F) : Presentation F V where
  names := A.names
  onto := A.onto
  congruent := A.congruent
  agrees := A.agrees
  params := A.params
  slots := A.slots
  available := A.available
  incidence := A.incidence
  trace := (A.query ops).text
  incident := A.incident
  trace_at := fun s _ h _ n _ k => (A.query_iff ops s n).trans (A.trace_iff o h k)

include A ops in
theorem no_separation (o : Ordinals F) : ¬Separates E M :=
  (A.presentation ops o).no_separation

include A ops in
theorem missing (o : Ordinals F) :
    ∃ (φ : Formula (Option (Option I))) (b : D), M b F.p ∧
      ¬∃ d, ∀ x, M x d ↔ M x F.p ∧ Holds E M φ (place (place F.env b) x) := by
  let P := A.presentation ops o
  obtain ⟨b,h,k⟩ := P.covers F.p
  exact ⟨P.bad,b,h,P.omitted k⟩

end Codes

end ReasonProblem.Diagrams.Coding
