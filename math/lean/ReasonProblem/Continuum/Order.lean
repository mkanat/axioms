import ReasonProblem.Continuum.Request

/-! Reasoning over all requests. No search over the family is licensed
by this proof. Inclusion compares only what is read. -/
namespace ReasonProblem.Continuum.Order
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

structure Valid (b : Request → Prop) : Prop where
  accepts : ∃ p, b p
  rejects : ∃ q, ¬b q
  lower : ∀ p q, p.lt q → b q → b p
  further : ∀ p, b p → ∃ q, p.lt q ∧ b q

structure Number where
  yes : Request → Prop
  ok : Valid yes

def incl (x y : Number) := ∀ p, x.yes p → y.yes p

variable {I : Type*} (F : I → Number)

def upper (x : Number) := ∀ i, incl (F i) x
def any (p : Request) := ∃ i, (F i).yes p

theorem valid (i : I) {u} (h : upper F u) : Valid (any F) where
  accepts := by
    obtain ⟨p,hp⟩ := (F i).ok.accepts
    exact ⟨p,i,hp⟩
  rejects := by
    obtain ⟨p,hp⟩ := u.ok.rejects
    exact ⟨p,fun ⟨j,e⟩ => hp (h j p e)⟩
  lower := fun p q t ⟨j,e⟩ => ⟨j,(F j).ok.lower p q t e⟩
  further := by
    rintro p ⟨j,e⟩
    obtain ⟨q,t,v⟩ := (F j).ok.further p e
    exact ⟨q,t,j,v⟩

theorem least (i : I) {u} (h : upper F u) :
    ∃ l, (∀ p, l.yes p ↔ any F p) ∧ upper F l ∧ ∀ y, upper F y → incl l y :=
  ⟨⟨any F,valid F i h⟩,fun _ => Iff.rfl,fun j _ e => ⟨j,e⟩,fun _ k p ⟨j,e⟩ => k j p e⟩

end ReasonProblem.Continuum.Order
