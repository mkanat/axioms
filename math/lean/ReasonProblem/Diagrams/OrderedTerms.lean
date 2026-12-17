import ReasonProblem.Diagrams.InternalSigns

/-! Ordered pairs and products in the proposed interpretation. The proof of
injectivity handles a pair with two equal components as well. -/
namespace ReasonProblem.Diagrams.Reflection
open MembershipSyntax Current
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

namespace Target

variable {U : Universe} [Fragment U] {a b x y t u v : Obj U}

def ordered (x y : Obj U) := pair (single x) (pair x y)

theorem pairEq (h : a ≈ᵛ x) (k : b ≈ᵛ y) : pair a b ≈ᵛ pair x y :=
  ext fun _ => pairAt.trans
    ((or_congr (eqEq (.refl _) h) (eqEq (.refl _) k)).trans pairAt.symm)

theorem orderedEq (h : a ≈ᵛ x) (k : b ≈ᵛ y) : ordered a b ≈ᵛ ordered x y :=
  pairEq (pairEq h h) (pairEq h k)

theorem inBoth (a b : Obj U) (z : Obj U) (h : z ∈ᵛ ordered a b) : a ∈ᵛ z :=
  (pairAt.mp h).elim (fun e => (pairLeft _ _).right e.symm)
    (fun e => (pairLeft _ _).right e.symm)

theorem inEither (h : t ∈ᵛ u) (k : u ∈ᵛ ordered a b) : t ≈ᵛ a ∨ t ≈ᵛ b :=
  (pairAt.mp k).elim (fun e => .inl (singleAt.mp (h.right e)))
    (fun e => pairAt.mp (h.right e))

theorem orderedInj (e : ordered a b ≈ᵛ ordered x y) : a ≈ᵛ x ∧ b ≈ᵛ y := by
  have p : a ≈ᵛ x := singleAt.mp (inBoth a b _ ((pairLeft _ _).right e.symm))
  refine ⟨p,?_⟩
  rcases inEither (pairRight a b) ((pairRight _ _).right e) with h | h
  · rcases inEither (pairRight x y) ((pairRight _ _).right e.symm) with k | k
    · exact h.trans (p.symm.trans k.symm)
    exact k.symm
  exact h

theorem pairIn (h : a ∈ᵛ x) (k : b ∈ᵛ x) : pair a b ∈ᵛ power x :=
  powerAt.mpr fun _ e => (pairAt.mp e).elim
    (fun p => h.left p.symm) (fun p => k.left p.symm)

theorem orderedIn (h : a ∈ᵛ x) (k : b ∈ᵛ y) :
    ordered a b ∈ᵛ power (power (combine x y)) :=
  have l : a ∈ᵛ combine x y := combineAt.mpr (.inl h)
  pairIn (pairIn l l) (pairIn l (combineAt.mpr (.inr k)))

variable {C : Context U} {f g s : C.X → Obj U}

theorem Term.ordered (h : Term C f) (k : Term C g) :
    Term C (fun w => Target.ordered (f w) (g w)) := h.single.pair (h.pair k)

def Components (x y t : Obj U) := ∃ a b, a ∈ᵛ x ∧ b ∈ᵛ y ∧ t ≈ᵛ ordered a b

theorem Term.components (h : Term C f) (k : Term C g) (d : Term C s) :
    Says C (fun w => Components (f w) (g w) (s w)) := by
  unfold Components
  apply Says.existsOne
  apply Says.existsOne
  have a := (Term.here C).old
  have b := Term.here C.more
  exact (a.mem h.old.old).and ((b.mem k.old.old).and (d.old.old.eq (a.ordered b)))

def product (x y : Obj U) :=
  cut (power (power (combine x y))) (Components x y)
    (Term.components (.param _) (.param _) (.here _))

theorem Term.product (h : Term C f) (k : Term C g) :
    Term C (fun w => Target.product (f w) (g w)) :=
  Term.cut (p := fun w => Components (f w) (g w)) (h.combine k).power.power
    (h.old.components k.old (.here _))

theorem productAt : t ∈ᵛ product x y ↔ Components x y t := by
  refine ⟨fun h => (cutAt.mp h).2,fun h => cutAt.mpr ⟨?_,h⟩⟩
  obtain ⟨a,b,l,r,e⟩ := h
  exact (orderedIn l r).left e.symm

theorem productPair : ordered a b ∈ᵛ product x y ↔ a ∈ᵛ x ∧ b ∈ᵛ y := by
  apply productAt.trans
  refine ⟨?_,fun ⟨l,r⟩ => ⟨_,_,l,r,.refl _⟩⟩
  rintro ⟨p,q,l,r,e⟩
  obtain ⟨u,v⟩ := orderedInj e
  exact ⟨l.left u.symm,r.left v.symm⟩

def Edge (g x y : Obj U) := ordered x y ∈ᵛ g

theorem Term.edge (d : Term C s) (h : Term C f) (k : Term C g) :
    Says C (fun w => Edge (s w) (f w) (g w)) := (h.ordered k).mem d

theorem edgeEq (d : t ≈ᵛ u) (h : a ≈ᵛ x) (k : b ≈ᵛ y) :
    Edge t a b ↔ Edge u x y := memEq (orderedEq h k) d

end Target

end ReasonProblem.Diagrams.Reflection
