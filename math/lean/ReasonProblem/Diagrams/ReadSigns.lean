import ReasonProblem.Diagrams.StableTest

/-! Total evaluation on signs. A malformed expression also receives a fixed
reading, so none of the inference rules relies on an unstated check for good
formation. -/
namespace ReasonProblem.Diagrams.Reflection
open MembershipSyntax Current
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

namespace Raw
open Sign

def val (ρ : Names) : Sign → Sign
  | .fork .tip i => ρ i
  | .fork Ink.literal t => t
  | .fork Ink.pair (.fork x y) => .fork (val ρ x) (val ρ y)
  | _ => .tip

abbrev Reply := {p : Prop // Firm p}

def truth : Sign → Names → Rows → Reply
  | .fork Ink.same (.fork x y),ρ,_ => ⟨_,Firm.equal (val ρ x) (val ρ y)⟩
  | .fork Ink.asks (.fork i x),ρ,δ =>
    ⟨_, (δ i).property (val ρ x)⟩
  | .fork Ink.both (.fork p q),ρ,δ =>
    ⟨_,(truth p ρ δ).property.and (truth q ρ δ).property⟩
  | .fork Ink.arrow (.fork p q),ρ,δ =>
    ⟨_,Firm.imp (p := (truth p ρ δ).val) (truth q ρ δ).property⟩
  | .fork Ink.each p,ρ,δ =>
    ⟨_,Firm.forallOver fun x => (truth p (add ρ x) δ).property⟩
  | .fork Ink.every p,ρ,δ =>
    ⟨_,Firm.forallOver fun U => (truth p ρ (add δ U)).property⟩
  | _,_,_ => ⟨False,Firm.no⟩

def holds (p : Sign) (ρ : Names) (δ : Rows) := (truth p ρ δ).val
def valid (p : Sign) := ∀ ρ δ, holds p ρ δ

theorem var_at (ρ : Names) (i : Sign) : val ρ (letter i) = ρ i := rfl

theorem arrow_at (p q : Sign) (ρ : Names) (δ : Rows) :
    holds (arrow p q) ρ δ ↔ (holds p ρ δ → holds q ρ δ) := Iff.rfl

end Raw

end ReasonProblem.Diagrams.Reflection
