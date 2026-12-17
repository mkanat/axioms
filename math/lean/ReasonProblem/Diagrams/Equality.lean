import ReasonProblem.Rules.Arguments

/-! A name has a numeral for a root and a predicate on pairs of numerals.
The predicate points from member to parent. Its induction rule is the
admissibility test. We identify names by matching members in both directions.
No choice of representatives, quotient or pre-existing notion of set is used. -/
namespace ReasonProblem.Diagrams
open Current
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

abbrev Edges := Count → Count → Prop

def Founded (E : Edges) :=
  ∀ P : Count → Prop, (∀ i, (∀ j, E j i → P j) → P i) → ∀ i, P i

structure Name where
  edge : Edges
  induction : Founded edge
  root : Count

def Name.node (a : Name) (i : Count) : Name := ⟨a.edge,a.induction,i⟩
def Name.child (a : Name) (i : Count) := a.edge i a.root

def Matches (E F R : Edges) := ∀ i j, R i j →
  (∀ u, E u i → ∃ v, F v j ∧ R u v) ∧
  (∀ v, F v j → ∃ u, E u i ∧ R u v)

def Same (a b : Name) := ∃ R, Matches a.edge b.edge R ∧ R a.root b.root
def Member (x a : Name) := ∃ i, a.child i ∧ Same x (a.node i)

end ReasonProblem.Diagrams

namespace MembershipSyntax
scoped infix:50 " ≈ᵈ " => ReasonProblem.Diagrams.Same
scoped infix:50 " ∈ᵈ " => ReasonProblem.Diagrams.Member
end MembershipSyntax

namespace ReasonProblem.Diagrams
open Current MembershipSyntax

variable {a b c x y : Name}

theorem Same.refl (a : Name) : a ≈ᵈ a :=
  ⟨Eq,by
    rintro i _ rfl
    exact ⟨fun u e => ⟨u,e,rfl⟩,fun u e => ⟨u,e,rfl⟩⟩,rfl⟩

theorem Same.symm (h : a ≈ᵈ b) : b ≈ᵈ a := by
  obtain ⟨R,m,r⟩ := h
  exact ⟨fun j i => R i j,fun j i e => ⟨(m i j e).2,(m i j e).1⟩,r⟩

theorem Same.trans (h : a ≈ᵈ b) (k : b ≈ᵈ c) : a ≈ᵈ c := by
  obtain ⟨R,m,r⟩ := h
  obtain ⟨S,n,s⟩ := k
  refine ⟨fun i l => ∃ j, R i j ∧ S j l,?_,_,r,s⟩
  rintro i l ⟨j,p,q⟩
  constructor
  · intro u e
    obtain ⟨v,f,t⟩ := (m _ _ p).1 u e
    obtain ⟨w,g,z⟩ := (n _ _ q).1 v f
    exact ⟨w,g,v,t,z⟩
  intro w g
  obtain ⟨v,f,z⟩ := (n _ _ q).2 w g
  obtain ⟨u,e,t⟩ := (m _ _ p).2 v f
  exact ⟨u,e,v,t,z⟩

theorem child_mem {i : Count} (e : a.child i) : a.node i ∈ᵈ a :=
  ⟨i,e,.refl _⟩

theorem Same.left (h : x ≈ᵈ y) (m : x ∈ᵈ a) : y ∈ᵈ a := by
  obtain ⟨i,e,k⟩ := m
  exact ⟨i,e,h.symm.trans k⟩

theorem Same.right (h : a ≈ᵈ b) (m : x ∈ᵈ a) : x ∈ᵈ b := by
  obtain ⟨R,g,r⟩ := h
  obtain ⟨u,e,t⟩ := m
  obtain ⟨v,f,k⟩ := (g _ _ r).1 u e
  exact ⟨v,f,t.trans ⟨R,g,k⟩⟩

theorem member_congr (e : x ≈ᵈ y) (k : a ≈ᵈ b) : x ∈ᵈ a ↔ y ∈ᵈ b :=
  ⟨fun m => k.right (e.left m),fun m => k.symm.right (e.symm.left m)⟩

/-- Put the root pair next to the union of all matches. No choice of
one matching relation for each child is needed. -/
theorem extensionality : a ≈ᵈ b ↔ ∀ x, x ∈ᵈ a ↔ x ∈ᵈ b := by
  refine ⟨fun h _ => member_congr (.refl _) h,fun h => ?_⟩
  refine ⟨fun i j => (i = a.root ∧ j = b.root) ∨ a.node i ≈ᵈ b.node j,?_,.inl ⟨rfl,rfl⟩⟩
  rintro i j (⟨rfl,rfl⟩|⟨R,m,r⟩)
  · constructor
    · intro u p
      obtain ⟨v,q,t⟩ := (h _).mp (child_mem (a := a) p)
      exact ⟨v,q,.inr t⟩
    intro v q
    obtain ⟨u,p,t⟩ := (h _).mpr (child_mem (a := b) q)
    exact ⟨u,p,.inr t.symm⟩
  constructor
  · intro u p
    obtain ⟨v,q,t⟩ := (m _ _ r).1 u p
    exact ⟨v,q,.inr ⟨R,m,t⟩⟩
  intro v q
  obtain ⟨u,p,t⟩ := (m _ _ r).2 v q
  exact ⟨u,p,.inr ⟨R,m,t⟩⟩

theorem induction (P : Name → Prop) (step : ∀ a, (∀ x, x ∈ᵈ a → P x) → P a)
    (a : Name) : P a := by
  suffices ∀ i, ∀ b, b ≈ᵈ a.node i → P b from this a.root a (.refl _)
  apply a.induction
  intro i ih b h
  apply step
  intro x m
  obtain ⟨j,e,k⟩ := h.right m
  exact ih j e x k

theorem no_self (a : Name) : ¬a ∈ᵈ a :=
  induction (fun b => ¬b ∈ᵈ b) (fun b ih m => ih b m m) a

end ReasonProblem.Diagrams
