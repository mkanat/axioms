import ReasonProblem.Diagrams.Choice

/-! Exactly when can one collect the outputs of a relation which
is single valued up to equality of sets? Extract presentations from a
bound by separating the members of each output from the union. -/
namespace ReasonProblem.Diagrams
open MembershipSyntax Current
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

def Functional (a : Name) (R : Name → Name → Prop) :=
  (∀ x, x ∈ᵈ a → ∃ y, R x y) ∧
  ∀ x y z, x ∈ᵈ a → R x y → R x z → y ≈ᵈ z

def Image (a : Name) (R : Name → Name → Prop) (b : Name) :=
  ∀ y, y ∈ᵈ b ↔ ∃ x, x ∈ᵈ a ∧ R x y

def Presented (a : Name) (R : Name → Name → Prop) :=
  ∃ f : Count → Name, ∀ i, a.child i → R (a.node i) (f i)

variable {a b : Name} {R : Name → Name → Prop}

theorem replacement (h : Stable R) (r : Functional a R) (g : Presented a R) :
    ∃ b, Image a R b := by
  obtain ⟨f,p⟩ := g
  refine ⟨assemble a.child f,fun y => (assembled _ _ _).trans ?_⟩
  constructor
  · rintro ⟨i,m,t⟩
    exact ⟨_,child_mem m,h (.refl _) t.symm (p i m)⟩
  rintro ⟨x,⟨i,m,t⟩,q⟩
  exact ⟨i,m,r.2 _ _ _ (child_mem m) (h t (.refl _) q) (p i m)⟩

theorem from_bound (h : Stable R) (r : Functional a R)
    (bound : ∀ x, x ∈ᵈ a → ∃ y, y ∈ᵈ b ∧ R x y) : Presented a R := by
  let Q := fun i z => ∃ y, y ∈ᵈ b ∧ R (a.node i) y ∧ z ∈ᵈ y
  have stable (i : Count) : Respects (Q i) := by
    rintro u v e ⟨y,g,t,m⟩
    exact ⟨y,g,t,e.left m⟩
  refine ⟨fun i => separate (union b) (Q i),fun i m => ?_⟩
  obtain ⟨y,g,t⟩ := bound _ (child_mem m)
  apply h (.refl _) _ t
  apply extensionality.mpr
  intro z
  apply Iff.trans _ (separation _ (stable i) z).symm
  constructor
  · intro k
    exact ⟨(in_union _ _).mpr ⟨y,g,k⟩,y,g,t,k⟩
  rintro ⟨_,v,_,p,q⟩
  exact (r.2 _ _ _ (child_mem m) p t).right q

theorem replacement_iff (h : Stable R) (r : Functional a R) :
    (∃ b, Image a R b) ↔ Presented a R := by
  refine ⟨?_,replacement h r⟩
  rintro ⟨b,g⟩
  apply from_bound (b := b) h r
  intro x m
  obtain ⟨y,t⟩ := r.1 x m
  exact ⟨y,(g y).mpr ⟨x,m,t⟩,t⟩

/-- A formula may specify a unique set without specifying a unique
diagram. This condition asks only for presentations of such outputs,
over an arbitrary predicate on numeral indices. -/
def Presentations :=
  ∀ (P : Count → Prop) (S : Count → Name → Prop),
    (∀ i, Respects (S i)) →
    (∀ i, P i → ∃ y, S i y) →
    (∀ i, P i → ∀ y z, S i y → S i z → y ≈ᵈ z) →
    ∃ f : Count → Name, ∀ i, P i → S i (f i)

def Replacement := ∀ (a : Name) (R : Name → Name → Prop),
  Stable R → Functional a R → ∃ b, Image a R b

theorem all_iff : Replacement ↔ Presentations := by
  constructor
  · intro rule P S stable total unique
    let R := fun x y => ∃ i, x ≈ᵈ ordinal i ∧ S i y
    have h : Stable R := by
      rintro x y u v t k ⟨i,g,q⟩
      exact ⟨i,t.symm.trans g,stable i k q⟩
    have r : Functional (segment P) R := by
      constructor
      · intro x m
        obtain ⟨i,p,t⟩ := (assembled _ _ _).mp m
        obtain ⟨y,q⟩ := total i p
        exact ⟨y,i,t,q⟩
      rintro x y z m ⟨i,t,g⟩ ⟨j,k,w⟩
      obtain rfl := ordinal_unique (t.symm.trans k)
      exact unique i ((in_segment _ _).mp (t.left m)) _ _ g w
    obtain ⟨f,p⟩ := (replacement_iff h r).mp (rule _ _ h r)
    refine ⟨fun i => f (Selection.key i i),fun i u => ?_⟩
    have k : (segment P).child (Selection.key i i) :=
      (at_root P ordinal _).mpr ⟨i,u,rfl⟩
    obtain ⟨j,t,q⟩ := p _ k
    have e : ordinal i ≈ᵈ ordinal j := (copy P ordinal i i).symm.trans t
    exact (ordinal_unique e).symm ▸ q
  intro give a R h r
  apply replacement h r
  exact give a.child (fun i => R (a.node i)) (fun _ {_ _} t p => h (.refl _) t p)
    (fun i m => r.1 _ (child_mem m)) (fun i m y z => r.2 _ y z (child_mem m))

/-- If a common bound is already given, neither a selection principle
nor a bound on the sizes of the outputs is needed. -/
theorem bounded_replacement (h : Stable R) (r : Functional a R)
    (bound : ∀ x, x ∈ᵈ a → ∃ y, y ∈ᵈ b ∧ R x y) : ∃ c, Image a R c :=
  replacement h r (from_bound h r bound)

end ReasonProblem.Diagrams
