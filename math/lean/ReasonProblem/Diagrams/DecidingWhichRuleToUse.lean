import ReasonProblem.Diagrams.AlternativeGroupingRules

/-! Even an arbitrary external decision of which rule to use at each
bracket, depending on any collection of Similarity answers, leaves an
omission. The rule itself only has to work where it is used. -/
namespace ReasonProblem.Diagrams.Reflection
open MembershipSyntax Current
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

namespace Target.Generation
open Sign Carrier SelfNames

variable {U : Universe} [Fragment U] {K : Carrier U}

open Raw.Build Space

inductive Menu (U : Universe) where
  | none
  | add {r : Obj U → Obj U → Obj U → Prop} : Ternary r → Menu U → Menu U

namespace Menu

def Offers (x y z : Obj U) : Menu U → Prop
  | .none => False
  | .add (r := r) _ m => (∀ v, r x y v ↔ v ≈ᵛ z) ∨ Offers x y z m

def rules : Menu U → System U
  | .none => oneRule (r := fun _ _ _ => False) (fun _ _ _ => .falsehood _)
  | .add h m => (rules m).addRule h

theorem available {m : Menu U} {x y z : Obj U} (k : Offers x y z m) :
    m.rules.Possible x y z := by
  induction m with
  | none => exact False.elim k
  | add h m i =>
    rcases k with a|a
    · exact System.newPossible m.rules h a
    exact (i a).before h

theorem omitted (m : Menu U) (s : Sign) (f : Sign → Obj U) (O b : Obj U)
    (h : ∀ x y, Built s x → Built s y → ¬Space.Same s x y →
      Offers (f x) (f y) (f (bracket x y)) m) :
    ∃ v, ¬v ∈ᵛ b ∧ ¬v ≈ᵛ O ∧ ∀ u, Built s u → ¬v ≈ᵛ f u :=
  m.rules.omitted s f O (fun x y i j k => available (h x y i j k)) b

end Menu

end Target.Generation

end ReasonProblem.Diagrams.Reflection
