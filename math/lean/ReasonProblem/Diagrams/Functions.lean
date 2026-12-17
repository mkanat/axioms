import ReasonProblem.Diagrams.Minima

/-! Ordered pairs and graphs are ordinary names. Every collection of
pairs drawn from two fixed diagrams can be formed by restricting their
product, even if no procedure for deciding the restriction is given. -/
namespace ReasonProblem.Diagrams
open MembershipSyntax Current
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

def ordered (x y : Name) := pair (pair x x) (pair x y)

variable {a b c d x y u v : Name}

theorem pair_congr (h : a ≈ᵈ b) (k : c ≈ᵈ d) : pair a c ≈ᵈ pair b d := by
  apply extensionality.mpr
  intro x
  exact (pairing _ _ _).trans ((or_congr
    ⟨fun t => t.trans h,fun t => t.trans h.symm⟩
    ⟨fun t => t.trans k,fun t => t.trans k.symm⟩).trans (pairing _ _ _).symm)

theorem ordered_congr (h : a ≈ᵈ b) (k : c ≈ᵈ d) : ordered a c ≈ᵈ ordered b d :=
  pair_congr (pair_congr h h) (pair_congr h k)

theorem mem_left (a b : Name) : a ∈ᵈ pair a b := (pairing _ _ _).mpr (.inl (.refl _))
theorem mem_right (a b : Name) : b ∈ᵈ pair a b := (pairing _ _ _).mpr (.inr (.refl _))

theorem singleton {x a : Name} (h : x ∈ᵈ pair a a) : x ≈ᵈ a :=
  ((pairing _ _ _).mp h).elim id id

theorem first_slot (h : ordered x y ≈ᵈ ordered u v) : x ≈ᵈ u := by
  rcases (pairing _ _ _).mp (h.right (mem_left _ _)) with e|e
  · exact singleton (e.right (mem_left _ _))
  exact (singleton (e.symm.right (mem_left _ _))).symm

theorem second_slot (h : ordered x y ≈ᵈ ordered u v) : y ≈ᵈ u ∨ y ≈ᵈ v := by
  rcases (pairing _ _ _).mp (h.right (mem_right _ _)) with e|e
  · exact .inl (singleton (e.right (mem_right _ _)))
  exact (pairing _ _ _).mp (e.right (mem_right _ _))

theorem ordered_iff : ordered x y ≈ᵈ ordered u v ↔ x ≈ᵈ u ∧ y ≈ᵈ v := by
  refine ⟨fun h => ⟨first_slot h,?_⟩,fun k => ordered_congr k.1 k.2⟩
  rcases second_slot h with e|e
  · rcases second_slot h.symm with t|t
    · exact e.trans ((first_slot h).symm.trans t.symm)
    exact t.symm
  exact e

def Relates (g x y : Name) := ordered x y ∈ᵈ g

def Stable (R : Name → Name → Prop) :=
  ∀ {x y u v}, x ≈ᵈ u → y ≈ᵈ v → R x y → R u v

def product (a b : Name) (R : Name → Name → Prop) :=
  assemble (fun i => a.child (Arity.firstPart i) ∧ b.child (Arity.secondPart i) ∧
    R (a.node (Arity.firstPart i)) (b.node (Arity.secondPart i)))
    (fun i => ordered (a.node (Arity.firstPart i)) (b.node (Arity.secondPart i)))

variable {R : Name → Name → Prop}

theorem graph (stable : Stable R) (a b z : Name) :
    z ∈ᵈ product a b R ↔ ∃ x y, x ∈ᵈ a ∧ y ∈ᵈ b ∧ R x y ∧ z ≈ᵈ ordered x y := by
  apply (assembled _ _ _).trans
  constructor
  · rintro ⟨k,⟨h,m,t⟩,e⟩
    exact ⟨_,_,child_mem h,child_mem m,t,e⟩
  rintro ⟨x,y,⟨i,h,q⟩,⟨j,m,p⟩,t,e⟩
  refine ⟨Selection.key i j,?_⟩
  rw [Arity.firstPart_key,Arity.secondPart_key]
  exact ⟨⟨h,m,stable q p t⟩,e.trans (ordered_congr q p)⟩

theorem lookup (stable : Stable R) (a b x y : Name) :
    Relates (product a b R) x y ↔ x ∈ᵈ a ∧ y ∈ᵈ b ∧ R x y := by
  apply (graph stable _ _ _).trans
  constructor
  · rintro ⟨u,v,h,k,p,t⟩
    obtain ⟨e,f⟩ := ordered_iff.mp t
    exact ⟨e.symm.left h,f.symm.left k,stable e.symm f.symm p⟩
  exact fun ⟨h,k,p⟩ => ⟨x,y,h,k,p,.refl _⟩

def FunctionOn (a g : Name) :=
  (∀ z, z ∈ᵈ g → ∃ x y, x ∈ᵈ a ∧ z ≈ᵈ ordered x y) ∧
  (∀ x, x ∈ᵈ a → ∃ y, Relates g x y) ∧
  ∀ x y v, Relates g x y → Relates g x v → y ≈ᵈ v

theorem function_graph (stable : Stable R)
    (total : ∀ x, x ∈ᵈ a → ∃ y, y ∈ᵈ b ∧ R x y)
    (unique : ∀ x y v, x ∈ᵈ a → R x y → R x v → y ≈ᵈ v) :
    FunctionOn a (product a b R) := by
  refine ⟨?_,?_,?_⟩
  · intro z h
    obtain ⟨u,v,m,_,_,t⟩ := (graph stable _ _ _).mp h
    exact ⟨u,v,m,t⟩
  · intro x h
    obtain ⟨y,k⟩ := total x h
    exact ⟨y,(lookup stable _ _ _ _).mpr ⟨h,k⟩⟩
  intro x y v p q
  obtain ⟨m,_,t⟩ := (lookup stable _ _ _ _).mp p
  exact unique _ _ _ m t ((lookup stable _ _ _ _).mp q).2.2

end ReasonProblem.Diagrams
