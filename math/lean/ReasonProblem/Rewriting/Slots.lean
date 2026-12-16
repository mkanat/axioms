import ReasonProblem.Formation.Mean

/-! Expand the descriptions to a common depth, using repeated
written references only. Swapping the labels in two slots is
a consequence of the elementary regroupings on descriptions. -/
namespace ReasonProblem.Rewriting
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false
open ReasonSpace ReasonSpace.Paper Term Current Arithmetic Quantity CollectionOrderSyntax

variable {I : Type} {a b c i : I} {t u v w x y : Term I} {n : Count}

def Level : Term I → Count → Prop
  | .point _,d => d = zero
  | .joint l r,d => ∃ k, d = next k ∧ Level l k ∧ Level r k

theorem level_pair (l : Level t n) (r : Level u n) : Level (joint t u) (next n) :=
  ⟨_,rfl,l,r⟩

theorem Level.halves (h : Level (joint t u) (next n)) : Level t n ∧ Level u n := by
  obtain ⟨k,e,g⟩ := h
  exact cancel e ▸ g

theorem Level.widen (h : Level t n) : ∀ k, ∃ v, Regroup t v ∧ Level v (k +ₙ n) := by
  apply Attach.every
  · exact ⟨t,.refl _,h⟩
  rintro k ⟨v,e,k⟩
  exact ⟨_,e.trans (.symm (.keep _)),level_pair k k⟩

theorem together (h : Level t n) {j : Count} (g : Level v j) :
    ∃ x y, Regroup t x ∧ Regroup v y ∧ Level x (n +ₙ j) ∧ Level y (n +ₙ j) := by
  obtain ⟨x,a,u⟩ := h.widen j
  obtain ⟨y,b,w⟩ := g.widen n
  exact ⟨_,_,a,b,commute j n ▸ u,w⟩

theorem expand (t : Term I) : ∃ n x, Regroup t x ∧ Level x n := by
  induction t with
  | point i => exact ⟨zero,_,.refl _,rfl⟩
  | joint _ _ l r =>
    obtain ⟨_,_,a,h⟩ := l
    obtain ⟨_,_,b,g⟩ := r
    obtain ⟨x,y,f,k,s,d⟩ := together h g
    exact ⟨_,_,.inside (a.trans f) (b.trans k),level_pair s d⟩

inductive Edit (a b : I) : Term I → Term I → Prop where
  | leaf : Edit a b (point a) (point b)
  | left {t u v : Term I} : Edit a b t u → Edit a b (joint t v) (joint u v)
  | right {t u v : Term I} : Edit a b t u → Edit a b (joint v t) (joint v u)

namespace Edit

theorem level (e : Edit a b t u) (h : Level t n) : Level u n := by
  induction e generalizing n with
  | leaf => exact h
  | left _ ih =>
    obtain ⟨_,rfl,l,r⟩ := h
    exact level_pair (ih l) r
  | right _ ih =>
    obtain ⟨_,rfl,l,r⟩ := h
    exact level_pair l (ih r)

theorem orient (e : Edit a b t u) (h : Level t (next n)) :
    ∃ p q z, Edit a b p q ∧ Level p n ∧ Regroup t (joint p z) ∧ Regroup u (joint q z) := by
  cases e with
  | leaf => exact (no_zero _ h).elim
  | left d => exact ⟨_,_,_,d,h.halves.1,.refl _,.refl _⟩
  | right d => exact ⟨_,_,_,d,h.halves.2,.swap _ _,.swap _ _⟩

theorem cross (e : Edit a b t u) (f : Edit b a v w) (h : Level t n) (g : Level v n) :
    Regroup (joint t v) (joint u w) := by
  induction e generalizing v w n with
  | leaf =>
    cases f with
    | leaf => exact .swap _ _
    | left | right =>
      obtain ⟨_,d,_⟩ := g
      exact (no_zero _ (d.symm.trans h)).elim
  | left e ih =>
    obtain ⟨k,rfl,l,r⟩ := h
    obtain ⟨_,_,_,d,p,c,s⟩ := f.orient g
    exact ((Regroup.inside (.refl _) c).trans (.exchange _ _ _ _)).trans
      ((Regroup.inside (ih d l p) (.refl _)).trans
        ((Regroup.exchange _ _ _ _).trans (.inside (.refl _) s.symm)))
  | right e ih =>
    obtain ⟨k,rfl,l,r⟩ := h
    obtain ⟨_,_,_,d,p,c,s⟩ := f.orient g
    exact ((Regroup.inside (.swap _ _) c).trans (.exchange _ _ _ _)).trans
      ((Regroup.inside (ih d r p) (.refl _)).trans
        ((Regroup.exchange _ _ _ _).trans (.inside (.swap _ _) s.symm)))

def alternatives (a b : I) : Term I → Term I → Prop
  | .point _,v => v = point b
  | .joint x y,v =>
    (∃ u, Edit a b x u ∧ v = joint u y) ∨ (∃ u, Edit a b y u ∧ v = joint x u)

theorem inspect (e : Edit a b t u) : alternatives a b t u := by
  cases e with
  | leaf => exact rfl
  | left k => exact .inl ⟨_,k,rfl⟩
  | right k => exact .inr ⟨_,k,rfl⟩

theorem undo (e : Edit a b t u) (f : Edit b a u v) (h : Level t n) : Regroup t v := by
  induction e generalizing n v with
  | leaf =>
    have eq : v = point a := inspect f
    exact eq ▸ Regroup.refl _
  | left d ih =>
    obtain ⟨_,_,l,r⟩ := h
    rcases inspect f with ⟨_,k,rfl⟩|⟨_,k,rfl⟩
    · exact .inside (ih k l) (.refl _)
    exact cross d k l r
  | right d ih =>
    obtain ⟨_,_,l,r⟩ := h
    rcases inspect f with ⟨_,k,rfl⟩|⟨_,k,rfl⟩
    · exact cross k d l r
    exact .inside (.refl _) (ih k r)

end Edit
end ReasonProblem.Rewriting
