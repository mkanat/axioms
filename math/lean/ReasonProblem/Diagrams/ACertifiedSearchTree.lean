import ReasonProblem.Diagrams.EnoughForOneCertifiedStep

/-! Enter the starting name at the blank. To combine two
results use only records and certificates in the current batch. The
smallest closed graph of this rule is itself definable. -/
namespace ReasonProblem.Diagrams.Reflection
open MembershipSyntax Current
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

namespace Target.Evidence
open Sign Carrier SelfNames

variable {U : Universe} [Fragment U] {K : Carrier U}

namespace Search
variable {f : Sign → Obj U} {R : Search K}

variable (R)

def enter (d g s z : Obj U) :=
  (s ≈ᵛ empty ∧ z ≈ᵛ K.literal R.start) ∨
    ∃ a b x y, a ∈ᵛ K.signs ∧ b ∈ᵛ K.signs ∧ x ∈ᵛ K.signs ∧ y ∈ᵛ K.signs ∧
      Edge g a x ∧ Edge g b y ∧ R.Step d x y z ∧ s ≈ᵛ K.bracket a b

def rule : Rule U where
  step := R.enter
  monotone := by
    rintro _ _ _ _ _ h (t|⟨a,b,x,y,k,l,m,n,p,q,r,u⟩)
    · exact .inl t
    exact .inr ⟨a,b,x,y,k,l,m,n,h _ _ p,h _ _ q,r,u⟩
  formula := by
    intro C d g s z u v i j
    unfold enter
    apply Says.or ((i.eq (.param _)).and (j.eq (.param _)))
    apply Says.existsOne
    apply Says.existsOne
    apply Says.existsOne
    apply Says.existsOne
    have a := (Term.here C).old.old.old
    have b := (Term.here C.more).old.old
    have x := (Term.here C.more.more).old
    have y := Term.here C.more.more.more
    apply Says.and (a.mem (.param _))
    apply Says.and (b.mem (.param _))
    apply Says.and (x.mem (.param _))
    apply Says.and (y.mem (.param _))
    apply Says.and (v.old.old.old.old.edge a x)
    apply Says.and (v.old.old.old.old.edge b y)
    apply Says.and (R.stepFormula u.old.old.old.old x y j.old.old.old.old)
    exact i.old.old.old.old.eq (K.bracketTerm a b)

def Run := R.rule.result K.signs

theorem runFormula {C : Context U} {d s x : C.X → Obj U}
    (i : Term C d) (j : Term C s) (k : Term C x) :
    Says C (fun w => R.Run (d w) (s w) (x w)) := R.rule.defined _ i j k

theorem startHere (d : Obj U) : R.Run d empty (K.literal R.start) :=
  Rule.unfoldAt.mpr ⟨⟨K.blank,K.lit _⟩,.inl ⟨.refl _,.refl _⟩⟩

end Search

end Target.Evidence

end ReasonProblem.Diagrams.Reflection
