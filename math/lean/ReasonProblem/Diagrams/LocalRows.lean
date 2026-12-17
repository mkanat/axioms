import ReasonProblem.Diagrams.SetGraphs

/-! A rule for filling one row of a table. It must be a first-order test. The
only other rows it can consult are at children and grandchildren of that sign.
All tests use specified bounds. -/
namespace ReasonProblem.Diagrams.Reflection
open MembershipSyntax Current
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

namespace Target

namespace Carrier
variable {U : Universe} [Fragment U] {K : Carrier U}

variable {P Q : Obj U → Prop} {x a b : Obj U}

def Below (K : Carrier U) (P : Obj U → Prop) (x : Obj U) :=
  ∀ a b, a ∈ᵛ K.signs → b ∈ᵛ K.signs → x ≈ᵛ K.bracket a b → P a ∧ P b

def Needs (K : Carrier U) (P : Obj U → Prop) (x : Obj U) :=
  K.Below (fun a => P a ∧ K.Below P a) x

theorem Below.map (h : K.Below P x) (f : ∀ a, a ∈ᵛ K.signs → P a → Q a) : K.Below Q x :=
  fun a b l r e => ⟨f a l (h a b l r e).1,f b r (h a b l r e).2⟩

theorem Below.swap (h : K.Below P x) (e : x ≈ᵛ a) : K.Below P a :=
  fun _ _ l r k => h _ _ l r (e.trans k)

theorem Below.zero (K : Carrier U) : K.Below P empty :=
  fun _ _ _ _ e => (K.apart _ _ e.symm).elim

theorem Below.pair (f : FormulaFor P) (l : a ∈ᵛ K.signs) (r : b ∈ᵛ K.signs)
    (h : P a) (k : P b) : K.Below P (K.bracket a b) := by
  intro x y i j e
  obtain ⟨u,v⟩ := parts l r i j e
  exact ⟨(f.respects u).mp h,(f.respects v).mp k⟩

theorem belowFormula (K : Carrier U) (f : Property P) : Property (K.Below P) := by
  intro C t h
  unfold Below
  apply Says.forallAll
  apply Says.forallAll
  have l := (Term.here C).old
  have r := Term.here C.more
  exact (l.mem (.param _)).imp ((r.mem (.param _)).imp
    ((h.old.old.eq (K.bracketTerm l r)).imp ((f l).and (f r))))

def Down (K : Carrier U) (D : Obj U) := ∀ a b, a ∈ᵛ K.signs → b ∈ᵛ K.signs →
  K.bracket a b ∈ᵛ D → a ∈ᵛ D ∧ b ∈ᵛ D

theorem downFormula (K : Carrier U) : Property K.Down := by
  intro C d k
  unfold Down
  apply Says.forallAll
  apply Says.forallAll
  have l := (Term.here C).old
  have r := Term.here C.more
  have v := k.old.old
  exact (l.mem (.param _)).imp ((r.mem (.param _)).imp
    (((K.bracketTerm l r).mem v).imp ((l.mem v).and (r.mem v))))

variable {D Y g h : Obj U}

theorem Down.below (k : K.Down D) (t : x ∈ᵛ D) :
    K.Below (fun a => a ∈ᵛ D) x :=
  fun a b l r e => k a b l r (t.left e)

def Agree (Y g h x : Obj U) := ∀ y, y ∈ᵛ Y → (Edge g x y ↔ Edge h x y)

theorem agreeFormula (Y g h : Obj U) : Property (Agree Y g h) := by
  intro C t k
  unfold Agree
  apply Says.forallAll
  have s := Term.here C
  exact (s.mem (.param _)).imp (((Term.param _).edge k.old s).iff
    ((Term.param _).edge k.old s))

theorem Down.needs (d : K.Down D) (k : K.Below (fun a => a ∈ᵛ D) x)
    (e : ∀ a, a ∈ᵛ K.signs → a ∈ᵛ D → Agree Y g h a) : K.Needs (Agree Y g h) x :=
  k.map fun a l t => ⟨e a l t,(d.below t).map e⟩

structure Operation (K : Carrier U) (Y : Obj U) where
  run : Obj U → Obj U → Obj U → Prop
  formula : ∀ {C : Context U} {x g y : C.X → Obj U}, Term C x → Term C g → Term C y →
    Says C (fun u => run (x u) (g u) (y u))
  uses : ∀ {x g h y : Obj U}, x ∈ᵛ K.signs → y ∈ᵛ Y →
    K.Needs (Agree Y g h) x → (run x g y ↔ run x h y)

end Carrier

end Target

end ReasonProblem.Diagrams.Reflection
