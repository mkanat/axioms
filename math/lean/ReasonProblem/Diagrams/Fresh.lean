import ReasonProblem.Diagrams.Rules

/-! A predicate is plentiful if it survives every finite list of exclusions. We
pull a finite list back through a relation by finite induction. Excluded middle
is an explicit input. -/
namespace ReasonProblem.Diagrams.Extended
open MembershipSyntax Current
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

open Extended.Seq Quantity CollectionOrderSyntax

abbrev Cases := ∀ Q : Prop, Q ∨ ¬Q

theorem witness (em : Cases) {α : Type} {P : α → Prop} (h : ¬∀ x, ¬P x) :
    ∃ x, P x :=
  (em (∃ x, P x)).resolve_right fun no => h fun x p => no ⟨x,p⟩

def Plenty (P : Value → Prop) := ∀ l : List Value, ∃ x, P x ∧ ¬Covers Eqv l x
def Many (a : Value) := Plenty (fun x => Inside x a)

variable {P Q : Value → Prop} {a b : Value}

theorem Plenty.keep (p : Plenty P) (g : ∀ x, P x → Q x) : Plenty Q := by
  intro l
  obtain ⟨x,h,k⟩ := p l
  exact ⟨x,g _ h,k⟩

theorem Plenty.remove (p : Plenty P) (l : List Value) :
    Plenty (fun x => P x ∧ ¬Covers Eqv l x) := by
  intro s
  obtain ⟨x,h,k⟩ := p (append l s)
  exact ⟨x,⟨h,fun e => k (combined.mpr (.inl e))⟩,fun e => k (combined.mpr (.inr e))⟩

def Reflects (R : Rel) :=
  ∀ ⦃x u y v⦄, R x u → R y v → Eqv u v → Eqv x y

theorem pullback (em : Cases) {R : Rel} (inj : Reflects R) (l : List Value) :
    ∃ s : List Value, ∀ x y, R x y → Covers Eqv l y → Covers Eqv s x := by
  induction l with
  | nil => exact ⟨[],fun _ _ _ ⟨_,h,_⟩ => h.elim⟩
  | cons a l ih =>
    obtain ⟨s,p⟩ := ih
    rcases em (∃ x y, R x y ∧ Eqv y a) with ⟨x,y,t,u⟩|k
    · refine ⟨x :: s,fun z w r h => start.mpr ?_⟩
      exact (start.mp h).imp (fun e => inj r t (e.trans u.symm)) (p _ _ r)
    exact ⟨s,fun x y r h => p _ _ r ((start.mp h).resolve_left (fun e => k ⟨x,y,r,e⟩))⟩

theorem Plenty.image (p : Plenty P) (em : Cases) (R : Rel) (inj : Reflects R)
    (f : ∀ x, P x → ∃ y, R x y ∧ Q y) : Plenty Q := by
  intro l
  obtain ⟨s,k⟩ := pullback em inj l
  obtain ⟨x,t,h⟩ := p s
  obtain ⟨y,r,g⟩ := f _ t
  exact ⟨y,g,fun e => h (k _ _ r e)⟩

def Single (x y : Value) := ∀ v, Inside v y ↔ Eqv v x

theorem reflects_single : Reflects Single := by
  intro x u y v h k t
  exact (k x).mp (t.1.push ((h x).mpr (.refl _)))

theorem old_bound (em : Cases) (a : Name) (l : List Value) :
    ∃ n, ∀ x, x ∈ᵈ a → Covers Eqv l (old x) →
      ∃ i, i <ₙ n ∧ a.child i ∧ x ≈ᵈ a.node i := by
  induction l with
  | nil => exact ⟨zero,fun _ _ ⟨_,h,_⟩ => h.elim⟩
  | cons v l ih =>
    obtain ⟨n,p⟩ := ih
    rcases em (∃ x, x ∈ᵈ a ∧ Eqv (old x) v) with ⟨x,⟨i,t,g⟩,e⟩|k
    · refine ⟨plus (next i) n,fun y m h => ?_⟩
      rcases start.mp h with r|r
      · exact ⟨i,le_sum _ _,t,(eqv_old.mp (r.trans e.symm)).trans g⟩
      obtain ⟨j,d,r,s⟩ := p _ m r
      exact ⟨j,d.then_le (le_sum_right _ _),r,s⟩
    exact ⟨n,fun x m h => p x m ((start.mp h).resolve_left fun t => k ⟨x,m,t⟩)⟩

theorem plenty_old (em : Cases) {a : Name} (h : ¬Bounded a) : Many (old a) := by
  intro l
  obtain ⟨n,p⟩ := old_bound em a l
  apply witness em
  intro k
  apply h
  refine ⟨n,fun x m => p x m ?_⟩
  exact (em _).resolve_right fun no => k (old x) ⟨old_inside.mpr m,no⟩

theorem abundant (em : Cases) (a : Value) : a.large → Many a := by
  apply build (fun a => a.large → Many a) _ _ _ _ a
  · exact fun _ h => plenty_old em h
  · exact fun _ _ _ h => h.elim
  · intro x h ih _
    apply Plenty.image (ih h) em Single reflects_single
    intro u p
    obtain ⟨v,q,r,_⟩ := once u
    exact ⟨_,q,(power_iff h).mpr (r x p)⟩
  intro x y ih jh h
  rcases h with p|q
  · exact Plenty.keep (ih p) fun _ m => combine_iff.mpr (.inl m)
  exact Plenty.keep (jh q) fun _ m => combine_iff.mpr (.inr m)

theorem finite_old (em : Cases) {a : Name} (h : Bounded a) :
    ∃ l, Lists l (old a) := by
  obtain ⟨n,p⟩ := h
  have scan : ∀ k, ∃ l : List Value, ∀ x, Covers Eqv l x ↔
      ∃ i, i <ₙ k ∧ a.child i ∧ Eqv x (old (a.node i)) := by
    apply Attach.every (fun k => ∃ l : List Value, ∀ x, Covers Eqv l x ↔
      ∃ i, i <ₙ k ∧ a.child i ∧ Eqv x (old (a.node i)))
    · exact ⟨[],fun _ => ⟨fun ⟨_,e,_⟩ => e.elim,fun ⟨i,g,_⟩ => (not_lt_zero i g).elim⟩⟩
    rintro k ⟨l,t⟩
    rcases em (a.child k) with q|q
    · refine ⟨old (a.node k) :: l,fun x => start.trans ?_⟩
      constructor
      · rintro (e|e)
        · exact ⟨k,before _,q,e⟩
        obtain ⟨i,r,u,v⟩ := (t x).mp e
        exact ⟨_,lt_next.mpr r.le,u,v⟩
      rintro ⟨i,r,u,v⟩
      rcases (lt_next.mp r).cases with rfl|d
      · exact .inl v
      exact .inr ((t x).mpr ⟨i,d,u,v⟩)
    refine ⟨l,fun x => (t x).trans ?_⟩
    exact ⟨fun ⟨_,r,u,v⟩ => ⟨_,lt_next.mpr r.le,u,v⟩,
      fun ⟨i,r,u,v⟩ => ⟨i,(lt_next.mp r).cases.resolve_left (fun e => q (e ▸ u)),u,v⟩⟩
  obtain ⟨l,t⟩ := scan n
  refine ⟨l,fun x => Iff.trans ?_ (t x).symm⟩
  constructor
  · intro m
    obtain ⟨q,e⟩ := in_old.mp m
    obtain ⟨i,u,v,w⟩ := p _ e
    exact ⟨i,u,v,(from_body q).trans (eqv_old.mpr w)⟩
  rintro ⟨i,_,v,w⟩
  exact w.symm.left (old_inside.mpr (child_mem v))

theorem small_list (em : Cases) (a : Value) : ¬a.large → ∃ l, Lists l a := by
  apply build (fun x => ¬x.large → ∃ l, Lists l x) _ _ _ _ a
  · exact fun _ h => finite_old em ((em _).resolve_right h)
  · exact fun x p _ _ => ⟨[x],fun u => (entry_iff p).trans
      ⟨fun e => ⟨x,.inl rfl,e⟩,fun ⟨v,t,e⟩ => single.mp t ▸ e⟩⟩
  · exact fun _ _ _ h => (h trivial).elim
  intro x y ih jh h
  obtain ⟨s,p⟩ := ih fun g => h (.inl g)
  obtain ⟨t,q⟩ := jh fun g => h (.inr g)
  exact ⟨append s t,fun u => combine_iff.trans ((or_congr (p u) (q u)).trans combined.symm)⟩

end ReasonProblem.Diagrams.Extended
