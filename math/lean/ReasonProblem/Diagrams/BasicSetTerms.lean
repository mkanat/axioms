import ReasonProblem.Diagrams.Fragment

/-! The defining graphs of Pairing, Union and Power Set are pure formulas.
Successor and binary union are written using these definitions. -/
namespace ReasonProblem.Diagrams.Reflection
open MembershipSyntax Current
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

namespace Target

variable {U : Universe} [Fragment U] {C : Context U}
  {x y : C.X → Obj U} {a b t u : Obj U}

namespace Term

theorem pair (h : Term C x) (k : Term C y) :
    Term C (fun w => Target.pair (x w) (y w)) :=
  byMembers _ (fun w z => z ≈ᵛ x w ∨ z ≈ᵛ y w)
    (((here _).eq h.old).or ((here _).eq k.old)) (fun _ _ => pairAt)

theorem power (h : Term C x) : Term C (fun w => Target.power (x w)) :=
  byMembers _ (fun w z => z ⊆ᵛ x w) ((here _).subset h.old) (fun _ _ => powerAt)

theorem union (h : Term C x) : Term C (fun w => Target.union (x w)) := by
  apply byMembers _ (fun w z => ∃ y, y ∈ᵛ x w ∧ z ∈ᵛ y) _ (fun _ _ => unionAt)
  apply Says.existsOne
  exact ((here _).mem h.old.old).and ((here _).old.mem (here _))

theorem cut {p : C.X → Obj U → Prop} {h : ∀ w, FormulaFor (p w)} (k : Term C x)
    (g : Says C.more (fun u => p u.1 u.2)) :
    Term C (fun w => Target.cut (x w) (p w) (h w)) :=
  byMembers _ (fun w z => z ∈ᵛ x w ∧ p w z)
    (((here _).mem k.old).and g) (fun _ _ => cutAt)

end Term

def combine (a b : Obj U) := union (pair a b)
def single (a : Obj U) := pair a a
def successor (a : Obj U) := combine a (single a)
def Transitive (a : Obj U) := ∀ b, b ∈ᵛ a → b ⊆ᵛ a

theorem Term.single (h : Term C x) : Term C (fun w => Target.single (x w)) := h.pair h
theorem Term.combine (h : Term C x) (k : Term C y) :
    Term C (fun w => Target.combine (x w) (y w)) := (h.pair k).union
theorem Term.successor (h : Term C x) :
    Term C (fun w => Target.successor (x w)) := h.combine h.single

omit [Fragment U] in
theorem transitiveFormula : Property (U := U) Transitive := by
  intro D s h
  unfold Transitive
  apply Says.forallAll
  exact ((Term.here _).mem h.old).imp ((Term.here _).subset h.old)

theorem pairLeft (a b : Obj U) : a ∈ᵛ pair a b := pairAt.mpr (.inl (.refl _))
theorem pairRight (a b : Obj U) : b ∈ᵛ pair a b := pairAt.mpr (.inr (.refl _))
theorem singleAt : t ∈ᵛ single a ↔ t ≈ᵛ a :=
  pairAt.trans ⟨fun e => e.elim id id,Or.inl⟩

theorem combineAt : t ∈ᵛ combine a b ↔ t ∈ᵛ a ∨ t ∈ᵛ b := by
  apply unionAt.trans
  constructor
  · rintro ⟨u,k,h⟩
    exact (pairAt.mp k).imp h.right h.right
  exact fun h => h.elim (fun k => ⟨_,pairLeft _ _,k⟩) (fun k => ⟨_,pairRight _ _,k⟩)

theorem successorAt : t ∈ᵛ successor a ↔ t ∈ᵛ a ∨ t ≈ᵛ a :=
  combineAt.trans (or_congr Iff.rfl singleAt)

theorem predecessor (a : Obj U) : a ∈ᵛ successor a := successorAt.mpr (.inr (.refl _))

theorem successorEq (h : a ≈ᵛ b) : successor a ≈ᵛ successor b :=
  ext fun _ => successorAt.trans
    ((or_congr (memEq (.refl _) h) (eqEq (.refl _) h)).trans successorAt.symm)

theorem successorApart (a : Obj U) : ¬empty ≈ᵛ successor a :=
  fun e => nothing ((predecessor _).right e.symm)

theorem transitiveEmpty : Transitive (U := U) empty := fun _ h => (nothing h).elim

theorem Transitive.step (h : Transitive a) : Transitive (Target.successor a) := by
  intro x k y g
  apply successorAt.mpr
  exact .inl ((successorAt.mp k).elim (fun m => h _ m _ g) g.right)

theorem Transitive.recover (h : Transitive a) : union (successor a) ≈ᵛ a := by
  apply ext
  intro t
  apply unionAt.trans
  refine ⟨?_,fun k => ⟨_,predecessor _,k⟩⟩
  rintro ⟨z,m,k⟩
  exact (successorAt.mp m).elim (fun u => h _ u _ k) k.right

theorem Transitive.injective (h : Transitive a) (k : Transitive b)
    (e : successor a ≈ᵛ successor b) : a ≈ᵛ b := by
  have c : union (successor a) ≈ᵛ union (successor b) := by
    apply ext
    intro t
    apply unionAt.trans
    apply Iff.trans _ unionAt.symm
    exact exists_congr fun _ => and_congr (memEq (.refl _) e) Iff.rfl
  exact h.recover.symm.trans (c.trans k.recover)

end Target

end ReasonProblem.Diagrams.Reflection
