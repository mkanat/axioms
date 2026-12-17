import ReasonProblem.Diagrams.TruthEquations

/-! Two more tables record which assignments are related by a substitution. A
supplied value reads a term in the sign case and a slot in the predicate case.
-/
namespace ReasonProblem.Diagrams.Reflection
open MembershipSyntax Current
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

namespace Target

namespace Carrier
variable {U : Universe} [Fragment U] {K : Carrier U}

structure Supply (K : Carrier U) (Y : Obj U) where
  value : Obj U → Obj U → Obj U
  term : ∀ {C : Context U} {a b : C.X → Obj U}, Term C a → Term C b →
    Term C (fun w => value (a w) (b w))

def termSupply (K : Carrier U) : K.Supply K.signs := ⟨K.val,K.valTerm⟩
def rowSupply (K : Carrier U) : K.Supply (power K.signs) := ⟨pull,Term.pull⟩

namespace Supply
variable {Y : Obj U} (A : K.Supply Y)

def Skip (K : Carrier U) (Y ρ σ : Obj U) := ∃ x, x ∈ᵛ Y ∧ ρ ≈ᵛ K.bind Y σ x

def Lift (K : Carrier U) (Y g s ρ σ : Obj U) := ∃ a b x,
  a ∈ᵛ functions K.signs Y ∧ b ∈ᵛ functions K.signs Y ∧ x ∈ᵛ Y ∧
  ρ ≈ᵛ K.bind Y a x ∧ σ ≈ᵛ K.bind Y b x ∧ Test g s a b

def Shift (s g ρ σ : Obj U) :=
  (s ≈ᵛ empty ∧ ρ ≈ᵛ σ) ∨
  K.One s Ink.name (fun _ => Skip K Y ρ σ) ∨
  K.One s Ink.literal (fun t => σ ≈ᵛ K.bind Y ρ (A.value ρ t)) ∨
  K.One s Ink.pair (fun t => Lift K Y g t ρ σ)

variable {C : Context U} {g s d e : C.X → Obj U}

theorem skipFormula (K : Carrier U) (Y : Obj U) (a : Term C d) (b : Term C e) :
    Says C (fun w => Skip K Y (d w) (e w)) := by
  unfold Skip
  apply Says.existsOne
  exact ((Term.here _).mem (.param _)).and (a.old.eq (K.bindTerm Y b.old (.here _)))

theorem liftFormula (K : Carrier U) (Y : Obj U) (v : Term C g) (u : Term C s)
    (a : Term C d) (b : Term C e) :
    Says C (fun w => Lift K Y (g w) (s w) (d w) (e w)) := by
  unfold Lift
  apply Says.existsOne
  apply Says.existsOne
  apply Says.existsOne
  have p := (Term.here C).old.old
  have q := (Term.here C.more).old
  have x := Term.here C.more.more
  apply Says.and (p.mem (.param _))
  apply Says.and (q.mem (.param _))
  apply Says.and (x.mem (.param _))
  apply Says.and (a.old.old.old.eq (K.bindTerm Y p x))
  apply Says.and (b.old.old.old.eq (K.bindTerm Y q x))
  exact testFormula v.old.old.old u.old.old.old p q

def shiftStep : K.Step (functions K.signs Y) (functions K.signs Y) where
  read := A.Shift
  formula := by
    intro C s g ρ σ k f l r
    unfold Shift
    apply Says.or ((k.eq (.param _)).and (l.eq r))
    apply Says.or
    · apply K.oneFormula Ink.name k
      exact skipFormula K Y l.old r.old
    apply Says.or
    · apply K.oneFormula Ink.literal k
      exact r.old.eq (K.bindTerm Y l.old (A.term l.old (.here _)))
    apply K.oneFormula Ink.pair k
    exact liftFormula K Y f.old (.here _) l.old r.old
  uses := by
    intro s g h ρ σ _ _ _ k
    refine or_congr Iff.rfl (or_congr Iff.rfl (or_congr Iff.rfl (oneChange ?_)))
    intro a i e
    have m := k.child i e
    constructor
    · rintro ⟨a,b,x,l,r,t,p,q,u⟩
      exact ⟨a,b,x,l,r,t,p,q,(m.test l r).mp u⟩
    rintro ⟨a,b,x,l,r,t,p,q,u⟩
    exact ⟨a,b,x,l,r,t,p,q,(m.test l r).mpr u⟩

def move (s ρ σ : Obj U) := Test A.shiftStep.table s ρ σ

end Supply

end Carrier

end Target

end ReasonProblem.Diagrams.Reflection
