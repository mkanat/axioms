import ReasonProblem.Diagrams.Functions

/-! Every domain and its union come with numeral indices. This gives a
choice graph internally. Choosing codes for a family of arbitrary outputs
that have no common bound is a separate question. -/
namespace ReasonProblem.Diagrams
open MembershipSyntax Current
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

def InhabitedByMember (a : Name) := ∃ x, x ∈ᵈ a

theorem foundation (em : ∀ Q : Prop, Q ∨ ¬Q) {a : Name} (m : InhabitedByMember a) :
    ∃ x, x ∈ᵈ a ∧ ∀ y, y ∈ᵈ x → ¬y ∈ᵈ a := by
  rcases em (∃ x, x ∈ᵈ a ∧ ∀ y, y ∈ᵈ x → ¬y ∈ᵈ a) with h|h
  · exact h
  obtain ⟨x,p⟩ := m
  exact (induction (fun b => ¬b ∈ᵈ a) (fun b ih q => h ⟨b,q,ih⟩) x p).elim

/-- Choose the first candidate in a *fixed* diagram for the bound. -/
def Pick (b : Name) (R : Name → Name → Prop) (x y : Name) :=
  ∃ i, Least (fun j => b.child j ∧ R x (b.node j)) i ∧ y ≈ᵈ b.node i

variable {a b : Name} {R : Name → Name → Prop}

theorem pick_stable (h : Stable R) (b : Name) : Stable (Pick b R) := by
  rintro x y u v e t ⟨i,⟨⟨p,q⟩,k⟩,z⟩
  exact ⟨i,⟨⟨p,h e (.refl _) q⟩,fun j m => k j ⟨m.1,h e.symm (.refl _) m.2⟩⟩,t.symm.trans z⟩

theorem select (em : ∀ Q : Prop, Q ∨ ¬Q) (h : Stable R)
    (total : ∀ x, x ∈ᵈ a → ∃ y, y ∈ᵈ b ∧ R x y) :
    ∃ g, FunctionOn a g ∧ ∀ x y, Relates g x y → y ∈ᵈ b ∧ R x y := by
  refine ⟨product a b (Pick b R),function_graph (pick_stable h _) ?_ ?_,?_⟩
  · intro x m
    obtain ⟨y,⟨i,p,t⟩,q⟩ := total x m
    obtain ⟨j,k⟩ := minimum em (P := fun j => b.child j ∧ R x (b.node j))
      ⟨i,p,h (.refl _) t q⟩
    exact ⟨_,child_mem k.1.1,j,k,.refl _⟩
  · rintro x y v _ ⟨i,p,t⟩ ⟨j,q,z⟩
    have e := p.unique q
    exact t.trans ((congrArg b.node e).symm ▸ z.symm : b.node i ≈ᵈ v)
  intro x y m
  obtain ⟨_,k,i,q,t⟩ := (lookup (pick_stable h _) _ _ _ _).mp m
  exact ⟨k,h (.refl _) t.symm q.1.2⟩

theorem choice (em : ∀ Q : Prop, Q ∨ ¬Q) (a : Name)
    (nonempty : ∀ x, x ∈ᵈ a → InhabitedByMember x) :
    ∃ g, FunctionOn a g ∧ ∀ x y, Relates g x y → y ∈ᵈ x := by
  have total : ∀ x, x ∈ᵈ a → ∃ y, y ∈ᵈ union a ∧ y ∈ᵈ x := by
    intro x m
    obtain ⟨y,k⟩ := nonempty x m
    exact ⟨y,(in_union _ _).mpr ⟨x,m,k⟩,k⟩
  obtain ⟨g,h,t⟩ := select em (R := fun x y => y ∈ᵈ x)
    (fun e k m => (member_congr k e).mp m) total
  exact ⟨g,h,fun x y m => (t x y m).2⟩

def Index (a x y : Name) := ∃ i, First a i ∧ x ≈ᵈ a.node i ∧ y ≈ᵈ ordinal i

theorem index_stable (a : Name) : Stable (Index a) := by
  rintro x y u v e t ⟨i,h,p,q⟩
  exact ⟨i,h,e.symm.trans p,t.symm.trans q⟩

def IntoOmega (a g : Name) :=
  FunctionOn a g ∧ (∀ x y, Relates g x y → y ∈ᵈ omega) ∧
    ∀ x u y, Relates g x y → Relates g u y → x ≈ᵈ u

theorem countable (em : ∀ Q : Prop, Q ∨ ¬Q) (a : Name) : ∃ g, IntoOmega a g := by
  refine ⟨product a omega (Index a),function_graph (index_stable _) ?_ ?_,
    fun x y m => ((lookup (index_stable _) _ _ _ _).mp m).2.1,?_⟩
  · intro x m
    obtain ⟨i,p,t⟩ := first_occurrence em m
    exact ⟨_,ordinal_mem i,i,p,t,.refl _⟩
  · rintro x y v _ ⟨i,h,p,q⟩ ⟨j,k,r,s⟩
    obtain rfl := h.unique k (p.symm.trans r)
    exact q.trans s.symm
  intro x u y h k
  obtain ⟨_,_,i,_,p,q⟩ := (lookup (index_stable _) _ _ _ _).mp h
  obtain ⟨_,_,j,_,r,s⟩ := (lookup (index_stable _) _ _ _ _).mp k
  obtain rfl := ordinal_unique (q.symm.trans s)
  exact p.trans r.symm

end ReasonProblem.Diagrams
