import ReasonProblem.Diagrams.CertificatesForFoundation

/-! A rule on binary relations with a parameter. The model can
form the smallest relation closed under it inside a given product. All
uses of expressibility here require pure first-order formulas. -/
namespace ReasonProblem.Diagrams.Reflection
open MembershipSyntax Current
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

namespace Target.Evidence
open Sign Carrier SelfNames

variable {U : Universe} [Fragment U] {K : Carrier U}

structure Rule (U : Universe) [Fragment U] where
  step : Obj U → Obj U → Obj U → Obj U → Prop
  monotone : ∀ {d g h x y}, (∀ a b, Edge g a b → Edge h a b) → step d g x y → step d h x y
  formula : ∀ {C : Context U} {d g x y : C.X → Obj U}, Term C d → Term C g →
    Term C x → Term C y → Says C (fun w => step (d w) (g w) (x w) (y w))

namespace Rule

variable (P : Rule U) (s : Obj U) {C : Context U}
  {d x y : C.X → Obj U}

def Closed (d g : Obj U) :=
  ∀ x y, x ∈ᵛ s → y ∈ᵛ s → P.step d g x y → Edge g x y

theorem closed : Relation (P.Closed s) := by
  intro C d g a b
  unfold Closed
  apply Says.forallAll
  apply Says.forallAll
  have x := (Term.here C).old
  have y := Term.here C.more
  exact (x.mem (.param _)).imp ((y.mem (.param _)).imp
    ((P.formula a.old.old b.old.old x y).imp (b.old.old.edge x y)))

def Need (d x y : Obj U) := ∀ g, P.Closed s d g → Edge g x y

theorem need (a : Term C d) (b : Term C x) (c : Term C y) :
    Says C (fun w => P.Need s (d w) (x w) (y w)) := by
  unfold Need
  apply Says.forallAll
  exact (P.closed s a.old (.here _)).imp ((Term.here _).edge b.old c.old)

def graph (d : Obj U) := draw s s (P.Need s d) (fun i j => P.need s (.param _) i j)
def result (d x y : Obj U) := Edge (P.graph s d) x y

theorem graphTerm (a : Term C d) : Term C (fun w => P.graph s (d w)) :=
  Term.draw (r := fun w => P.Need s (d w)) (h := fun _ => fun i j => P.need s (.param _) i j)
    (.param _) (.param _)
    (P.need s a.old.old (Term.here _).old (.here _))

theorem defined (a : Term C d) (b : Term C x) (c : Term C y) :
    Says C (fun w => P.result s (d w) (x w) (y w)) := (P.graphTerm s a).edge b c

end Rule

end Target.Evidence

end ReasonProblem.Diagrams.Reflection
