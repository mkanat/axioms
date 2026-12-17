import ReasonProblem.Diagrams.ReadingOtherCodes

/-! In particular a total binary operation expressed in the interpretation
cannot generate everything from one initial object. Otherwise the values
themselves would serve as alternate codes and membership would be its own
forbidden test. -/
namespace ReasonProblem.Diagrams.Reflection
open MembershipSyntax Current
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

namespace Target.SelfNames
open Sign Carrier

variable {U : Universe} [Fragment U] {K : Carrier U}

variable {r : Obj U → Obj U → Obj U → Prop} {f : Sign → Obj U}

theorem noCombination (c : Covers f) (h : Ternary r)
    (g : ∀ i j z, r (f i) (f j) z ↔ z ≈ᵛ f (fork i j)) : False :=
  let p : Spelling U := ⟨f,r,h,g⟩
  p.noTest f c (r := Mem) (fun x y => x.mem y) (fun _ _ => Iff.rfl)

theorem noAlternate {V : Type} (P : Spelling U) (f : Sign → Obj U) (c : Covers f)
    (p : Formula (Option (Option V))) (σ : V → Obj U) :
    ¬∀ i j, Holds Equal Mem p (place (place σ (P.code i)) (P.code j)) ↔ f i ∈ᵛ f j :=
  P.noTest f c (atTwoFormula p σ)

theorem noAlternateTable (P : Spelling U) (f : Sign → Obj U) (c : Covers f) (g : Obj U) :
    ¬∀ i j, Edge g (P.code i) (P.code j) ↔ f i ∈ᵛ f j :=
  P.noTest f c (r := Edge g) (fun a b => (Term.param _).edge a b)

end Target.SelfNames

end ReasonProblem.Diagrams.Reflection
