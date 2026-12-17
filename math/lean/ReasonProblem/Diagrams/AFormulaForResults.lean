import ReasonProblem.Diagrams.RulesForGeneration

/-! Both justification of a single entry and verification of a whole table
use just the pure set language. Tables may be unrelated to one another. -/
namespace ReasonProblem.Diagrams.Reflection
open MembershipSyntax Current
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

namespace Target.Generation
open Sign Carrier SelfNames

variable {U : Universe} [Fragment U] {K : Carrier U}

namespace System
variable {P : System U}

variable (P : System U) (K : Carrier U)

def Justifies (g s z : Obj U) :=
  (z ∈ᵛ P.seeds ∧ s ≈ᵛ leaf z) ∨
    ∃ t p q x y, t ∈ᵛ P.labels ∧ p ∈ᵛ P.space K ∧ q ∈ᵛ P.space K ∧
      s ≈ᵛ P.stepCode K t p q ∧ Edge g p x ∧ Edge g q y ∧ P.run t x y z

def Valid (g : Obj U) := ∀ s z, Edge g s z → P.Justifies K g s z

def Result (s z : Obj U) := ∃ g, P.Valid K g ∧ Edge g s z

theorem resultFormula : Relation (P.Result K) := by
  intro C u v h k
  unfold Result
  apply Says.existsOne
  apply Says.and _ ((Term.here _).edge h.old k.old)
  unfold Valid
  apply Says.forallAll
  apply Says.forallAll
  have g := (Term.here C).old.old
  have s := (Term.here C.more).old
  have z := Term.here C.more.more
  apply Says.imp (g.edge s z)
  unfold Justifies
  apply Says.or ((z.mem (.param _)).and (s.eq (leafTerm z)))
  apply Says.existsOne
  apply Says.existsOne
  apply Says.existsOne
  apply Says.existsOne
  apply Says.existsOne
  have t := (Term.here C.more.more.more).old.old.old.old
  have p := (Term.here C.more.more.more.more).old.old.old
  have q := (Term.here C.more.more.more.more.more).old.old
  have x := (Term.here C.more.more.more.more.more.more).old
  have y := Term.here C.more.more.more.more.more.more.more
  have r := g.old.old.old.old.old
  apply Says.and (t.mem (.param _))
  apply Says.and (p.mem (.param _))
  apply Says.and (q.mem (.param _))
  apply Says.and (s.old.old.old.old.old.eq (P.stepTerm K t p q))
  apply Says.and (r.edge p x)
  apply Says.and (r.edge q y)
  exact P.formula t x y z.old.old.old.old.old

end System

end Target.Generation

end ReasonProblem.Diagrams.Reflection
