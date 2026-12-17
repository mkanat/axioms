import ReasonProblem.Diagrams.ALegalGroupingInterpretation

/-! Put a new rule beside an existing system. A tag distinguishes the
new rule from all earlier rules, without ordering or enumerating the labels. -/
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

variable {P : System U} {r : Obj U → Obj U → Obj U → Prop}
  {t x y z : Obj U}

def newLabel := single (empty (U := U))

def alternatives (P : System U) (r : Obj U → Obj U → Obj U → Prop) (i x y z : Obj U) :=
  (i ≈ᵛ ordered newLabel empty ∧ r x y z) ∨
  ∃ j, j ∈ᵛ P.labels ∧ i ≈ᵛ ordered empty j ∧ P.run j x y z

def addRule (P : System U) (h : Ternary r) : System U where
  seeds := P.seeds
  labels := combine (single (ordered newLabel empty)) (product (single empty) P.labels)
  run := P.alternatives r
  formula := by
    intro C f g u v i x y z
    unfold alternatives
    apply Says.or ((i.eq (.param _)).and (h x y z))
    apply Says.existsOne
    have j := Term.here C
    exact (j.mem (.param _)).and ((i.old.eq ((Term.param _).ordered j)).and
      (P.formula j x.old y.old z.old))

theorem different : ¬(newLabel (U := U)) ≈ᵛ empty :=
  fun h => nothing ((pairLeft _ _).right h)

theorem firstRule (P : System U) (h : Ternary r) (x y z : Obj U) :
    (P.addRule h).run (ordered newLabel empty) x y z ↔ r x y z := by
  refine ⟨?_,fun w => .inl ⟨.refl _,w⟩⟩
  rintro (⟨_,a⟩|⟨_,_,e,_⟩)
  · exact a
  exact (different (orderedInj e).1).elim

theorem earlier (h : Ternary r) (k : t ∈ᵛ P.labels) (x y z : Obj U) :
    (P.addRule h).run (ordered empty t) x y z ↔ P.run t x y z := by
  refine ⟨?_,fun w => .inr ⟨t,k,.refl _,w⟩⟩
  rintro (⟨e,_⟩|⟨_,_,e,a⟩)
  · exact (different (orderedInj e).1.symm).elim
  exact (P.change (orderedInj e).2 (.refl _) (.refl _) (.refl _)).mpr a

def Possible (P : System U) (x y z : Obj U) :=
  ∃ t, t ∈ᵛ P.labels ∧ ∀ v, P.run t x y v ↔ v ≈ᵛ z

theorem newPossible (P : System U) (h : Ternary r) (e : ∀ v, r x y v ↔ v ≈ᵛ z) :
    (P.addRule h).Possible x y z :=
  ⟨_,combineAt.mpr (.inl (pairLeft _ _)),fun v => (P.firstRule h x y v).trans (e v)⟩

theorem Possible.before (h : Ternary r) (a : P.Possible x y z) :
    (P.addRule h).Possible x y z := by
  obtain ⟨t,k,e⟩ := a
  exact ⟨_,combineAt.mpr (.inr (productPair.mpr ⟨pairLeft _ _,k⟩)),
    fun v => (earlier h k x y v).trans (e v)⟩

end System

end Target.Generation

end ReasonProblem.Diagrams.Reflection
