import ReasonProblem.Diagrams.TheBracketTable

/-! A reader is a formula on internal sign objects, together with four chosen
external names. Its specification below demands correctness only on the
literals, for an arbitrary external naming convention. -/
namespace ReasonProblem.Diagrams.Reflection
open MembershipSyntax Current
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

namespace Target.SelfNames
open Sign Carrier

variable {U : Universe} [Fragment U] {K : Carrier U}

structure Reader (K : Carrier U) where
  test : Obj U → Obj U → Prop
  formula : Relation test
  start : Sign
  zero : Sign
  one : Sign
  records : Sign

def Names (K : Carrier U) (f : Sign → Obj U) (x a : Obj U) :=
  ∃ i, x ≈ᵛ K.literal i ∧ f i ≈ᵛ a

def Covers (f : Sign → Obj U) := ∀ x, ∃ i, f i ≈ᵛ x

def Correct (K : Carrier U) (f : Sign → Obj U) (p : Obj U → Obj U → Prop) :=
  ∀ i j, p (K.literal i) (K.literal j) ↔ f i ∈ᵛ f j

structure Faithful (f : Sign → Obj U) (r : Reader K) : Prop where
  correct : Correct K f r.test
  start : f r.start ≈ᵛ node empty
  zero : f r.zero ≈ᵛ empty
  one : f r.one ≈ᵛ mark
  records : f r.records ≈ᵛ table K

variable {f : Sign → Obj U} {r : Reader K} {p : Obj U → Obj U → Prop}
  {d x y a b : Obj U}

theorem supply (a : Relation p) (h : Correct K f p) (k : Covers f) :
    ∃ r : Reader K, Faithful f r ∧ ∀ x y, r.test x y ↔ p x y := by
  obtain ⟨s,m⟩ := k (node empty)
  obtain ⟨e,n⟩ := k empty
  obtain ⟨i,w⟩ := k mark
  obtain ⟨t,u⟩ := k (table K)
  exact ⟨⟨p,a,s,e,i,t⟩,⟨h,m,n,w,u⟩,fun _ _ => Iff.rfl⟩

theorem Names.literal (K : Carrier U) (f : Sign → Obj U) (i : Sign) :
    Names K f (K.literal i) (f i) := ⟨i,.refl _,.refl _⟩

theorem Names.change (h : Names K f x a) (u : x ≈ᵛ y) (v : a ≈ᵛ b) : Names K f y b :=
  let ⟨i,e,g⟩ := h
  ⟨i,u.symm.trans e,g.trans v⟩

theorem Spelled.names (h : Spelled K d) (k : x ∈ᵛ d) (f : Sign → Obj U) : ∃ a, Names K f x a :=
  let ⟨i,g⟩ := h _ k
  ⟨f i,i,g,.refl _⟩

theorem Faithful.read (h : Faithful f r) (l : Names K f x a) (m : Names K f y b) :
    r.test x y ↔ a ∈ᵛ b := by
  obtain ⟨i,t,u⟩ := l
  obtain ⟨j,v,w⟩ := m
  exact (Relation.respects r.formula t v).trans ((h.correct i j).trans (memEq u w))

end Target.SelfNames

end ReasonProblem.Diagrams.Reflection
