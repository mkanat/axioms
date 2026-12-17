import ReasonProblem.Diagrams.EachProgramStep

/-! An accepting trace ends at a blank. A bracket records
the exact next configuration and the rest of the trace. Check it by
closing a graph under one rule. -/
namespace ReasonProblem.Diagrams.Reflection
open MembershipSyntax Current
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

namespace Target.Evidence
open Sign Carrier SelfNames

variable {U : Universe} [Fragment U] {K : Carrier U}

namespace Machine

variable (K : Carrier U) {r : Obj U → Obj U → Prop}

def verifies (r : Obj U → Obj U → Prop) (g x w : Obj U) :=
  (w ≈ᵛ empty ∧ r x empty) ∨
    ∃ y v, y ∈ᵛ K.signs ∧ v ∈ᵛ K.signs ∧ w ≈ᵛ K.bracket y v ∧
      r x (K.bracket empty y) ∧ Edge g y v

def verifierRule (h : Relation r) : Rule U where
  step _ := verifies K r
  monotone := by
    rintro _ _ _ _ _ k (v|⟨y,t,p,q,u,m,e⟩)
    · exact .inl v
    exact .inr ⟨y,t,p,q,u,m,k _ _ e⟩
  formula := by
    intro C _ g x w _ i j k
    unfold verifies
    apply Says.or ((k.eq (.param _)).and (h j (.param _)))
    apply Says.existsOne
    apply Says.existsOne
    have y := (Term.here C).old
    have v := Term.here C.more
    exact (y.mem (.param _)).and ((v.mem (.param _)).and
      ((k.old.old.eq (K.bracketTerm y v)).and
        ((h j.old.old (K.bracketTerm (.param _) y)).and (i.old.old.edge y v))))

def check (h : Relation r) := (verifierRule K h).result K.signs empty

theorem formula (h : Relation r) : Relation (check K h) :=
  fun a b => (verifierRule K h).defined _ (.param _) a b

theorem checkAt (h : Relation r) (x w : Sign) :
    check K h (K.literal x) (K.literal w) ↔
      verifies K r ((verifierRule K h).graph K.signs empty) (K.literal x) (K.literal w) :=
  Rule.unfoldAt.trans ⟨And.right,fun g => ⟨⟨K.lit _,K.lit _⟩,g⟩⟩

end Machine

end Target.Evidence

end ReasonProblem.Diagrams.Reflection
