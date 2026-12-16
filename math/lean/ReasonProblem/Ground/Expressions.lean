import ReasonProblem.Ground.Data

/-! Building a value uses only the literal rules on existing
participants. All intermediate expressions are legal. The result
calculated at the two formal roles is exact for every assignment. -/
namespace ReasonProblem.Ground
open ReasonSpace ReasonSpace.Paper Current Written Questions Inscription
open Numerals (Numeral wrap)
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

variable {I J V W : Type} {a b : I}

variable {r : V → Term I} {u : V → Count} {e : Expr V} {t : Term I}

theorem formed (ab : a ≠ b) (h : Build a b r e t) : Numeral a b t ∧ Legal t := by
  suffices n : Numeral a b t from ⟨n,(Formation.represented ab n).1⟩
  induction e generalizing t with
  | var => exact h.2.1
  | base => cases h; exact .base
  | step _ ih =>
    obtain ⟨x,p,rfl⟩ := h
    exact .more (ih p)
  | add _ _ l g =>
    obtain ⟨x,y,p,q,rfl⟩ := h
    exact Numerals.addition (l p) (g q)
  | mul _ _ l g =>
    obtain ⟨x,y,p,q,rfl⟩ := h
    exact Numerals.multiplication (l p) (g q)

theorem add (a b : I) (y : Count) : ∀ x,
    Numerals.add a (useAt a b x) (useAt a b y) = useAt a b (plus x y) :=
  Attach.every _ rfl fun _ h => congrArg (wrap a) h

theorem mul (a b : I) (y : Count) : ∀ x,
    Numerals.mul a b (useAt a b x) (useAt a b y) = useAt a b (times x y) :=
  Attach.every _ rfl fun _ h => (congrArg (Numerals.add a (useAt a b y)) h).trans
    (add _ _ _ _)

theorem computes (ab : a ≠ b) (g : ∀ i, Gives a b (r i) (u i)) (e : Expr V) (t : Term I) :
    Build a b r e t ↔ t = useAt a b (e.read u) := by
  induction e generalizing t with
  | var i =>
    constructor
    · rintro ⟨_,n,k⟩
      have f : Gives a b (r i) (Spelling.erase t) :=
        ⟨(g i).1,by rw [Spelling.recover n]; exact k⟩
      exact (Spelling.recover n).symm.trans (congrArg (useAt a b) (f.unique ab (g i)))
    rintro rfl
    exact ⟨(g i).1,Spelling.names _ _ _,(g i).2⟩
  | base => exact Iff.rfl
  | step x ih =>
    constructor
    · rintro ⟨v,k,rfl⟩
      exact congrArg (wrap a) ((ih _).mp k)
    rintro rfl
    exact ⟨_,(ih _).mpr rfl,rfl⟩
  | add x y l k =>
    constructor
    · rintro ⟨v,w,c,d,rfl⟩
      exact (congrArg₂ (Numerals.add a) ((l _).mp c) ((k _).mp d)).trans (add _ _ _ _)
    rintro rfl
    exact ⟨_,_,(l _).mpr rfl,(k _).mpr rfl,(add _ _ _ _).symm⟩
  | mul x y l k =>
    constructor
    · rintro ⟨v,w,c,d,rfl⟩
      exact (congrArg₂ (Numerals.mul a b) ((l _).mp c) ((k _).mp d)).trans (mul _ _ _ _)
    rintro rfl
    exact ⟨_,_,(l _).mpr rfl,(k _).mpr rfl,(mul _ _ _ _).symm⟩

theorem equation (ab : a ≠ b) (g : ∀ i, Gives a b (r i) (u i)) (p q : Expr V) :
    Equation a b r p q ↔ p.read u = q.read u := by
  constructor
  · rintro ⟨x,y,h,k,e⟩
    rw [(computes ab g _ _).mp h,(computes ab g _ _).mp k] at e
    exact (Formation.exact ab _ _).mp e
  exact fun h => ⟨_,_,(computes ab g _ _).mpr rfl,(computes ab g _ _).mpr rfl,
    (Formation.exact ab _ _).mpr h⟩

/-- No choice of a whole function of representatives is needed.
Even with arbitrary free labels only the occurrences are used. -/
theorem occurs (ab : a ≠ b) (g : ∀ i, Number a b (r i)) (e : Expr V) :
    ∃! t, Build a b r e t := by
  induction e with
  | var i =>
    obtain ⟨n,h⟩ := (g i).read
    refine ⟨useAt a b n,⟨h.1,Spelling.names _ _ _,h.2⟩,?_⟩
    rintro y ⟨_,l,k⟩
    have v : Gives a b (r i) (Spelling.erase y) :=
      ⟨h.1,by rw [Spelling.recover l]; exact k⟩
    exact (Spelling.recover l).symm.trans (congrArg (useAt a b) (v.unique ab h))
  | base => exact ⟨_,rfl,fun _ e => e⟩
  | step _ h =>
    obtain ⟨x,f,u⟩ := h
    refine ⟨_,⟨_,f,rfl⟩,?_⟩
    rintro _ ⟨y,k,rfl⟩
    exact congrArg _ (u _ k)
  | add _ _ l k =>
    obtain ⟨x,f,u⟩ := l
    obtain ⟨y,g,v⟩ := k
    refine ⟨_,⟨_,_,f,g,rfl⟩,?_⟩
    rintro _ ⟨a,b,i,j,rfl⟩
    exact congrArg₂ _ (u _ i) (v _ j)
  | mul _ _ l k =>
    obtain ⟨x,f,u⟩ := l
    obtain ⟨y,g,v⟩ := k
    refine ⟨_,⟨_,_,f,g,rfl⟩,?_⟩
    rintro _ ⟨a,b,i,j,rfl⟩
    exact congrArg₂ _ (u _ i) (v _ j)

end ReasonProblem.Ground
