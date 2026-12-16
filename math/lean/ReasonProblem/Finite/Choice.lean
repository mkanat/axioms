import ReasonProblem.Finite.Graph

/-! What information suffices to give a single graph? Existence of
a finite answer and a program taking the domain as input have different
quantifier orders. -/
namespace ReasonProblem.Selection
open Current Arithmetic Quantity CollectionOrderSyntax Script Instructions
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

def Covers (a : Count) (R : Count → Count → Prop) :=
  ∀ x, member x a = true → ∃ y, R x y

theorem choose_values (a : Count) (R : Count → Count → Prop) (h : Covers a R) :
    ∃ g, ∀ x, member x a = true → R x (read g x) := by
  have grow : ∀ n, ∃ g, ∀ x, x <ₙ n → member x a = true → R x (read g x) := by
    apply Attach.every (fun n => ∃ g, ∀ x, x <ₙ n → member x a = true → R x (read g x))
    · exact ⟨zero,fun x t => (not_lt_zero x t).elim⟩
    rintro n ⟨g,ok⟩
    cases m : member n a with
    | false =>
      refine ⟨g,?_⟩
      intro x k hx
      rcases (lt_next.mp k).cases with rfl|d
      · exact (Bool.false_ne_true (m.symm.trans hx)).elim
      exact ok x d hx
    | true =>
      obtain ⟨y,r⟩ := h n m
      let f := fun x => if agrees x n then y else read g x
      refine ⟨graph a f,?_⟩
      intro x k hx
      rw [read_graph _ _ _ hx]
      unfold f
      rcases (lt_next.mp k).cases with rfl|d
      · rw [ite_eq_left ((agrees_iff _ _).mpr rfl)]
        exact r
      rw [ite_eq_right (fun t => d.ne ((agrees_iff _ _).mp t))]
      exact ok x d hx
  obtain ⟨g,ok⟩ := grow a
  exact ⟨g,fun x hx => ok x (smaller hx) hx⟩

theorem finite_code (a : Count) (R : Count → Count → Prop) :
    Covers a R ↔ ∃ c : Code .num .num, ∀ x, member x a = true → R x (eval c x) := by
  constructor
  · intro h
    obtain ⟨g,k⟩ := choose_values _ _ h
    let c := fetch (value .num g) (use .num)
    exact ⟨c.code,fun x hx => (c.ok x).symm ▸ k x hx⟩
  exact fun ⟨_,ok⟩ x hx => ⟨_,ok x hx⟩

theorem choice (a : Count) (R : Count → Count → Prop) (h : Covers a R) :
    ∃ g, (∀ u, member u g = true → ∃ x y, member x a = true ∧ R x y ∧ u = key x y) ∧
      ∀ x, member x a = true → ∃! y, relates g x y = true := by
  obtain ⟨r,ok⟩ := choose_values a R h
  refine ⟨graph a (read r),?_,?_⟩
  · intro u hu
    obtain ⟨x,hx,e⟩ := (in_graph _ _ _).mp hu
    exact ⟨x,_,hx,ok x hx,e⟩
  exact fun x hx => ⟨read r x,(lookup _ _ _ _).mpr ⟨hx,rfl⟩,
    fun _ k => ((lookup _ _ _ _).mp k).2⟩

theorem replacement (a : Count) (R : Count → Count → Prop)
    (h : ∀ x, member x a = true → ∃! y, R x y) :
    ∃ b, ∀ y, member y b = true ↔ ∃ x, member x a = true ∧ R x y := by
  obtain ⟨g,k⟩ := choose_values a R (fun x hx => (h x hx).exists)
  refine ⟨image a (read g),fun y => (in_image _ _ _).trans ?_⟩
  exact ⟨fun ⟨x,hx,e⟩ => ⟨x,hx,e.symm ▸ k x hx⟩,
    fun ⟨x,hx,r⟩ => ⟨x,hx,(h x hx).unique r (k x hx)⟩⟩

def Separates (a : Count) (P : Count → Prop) (b : Count) :=
  ∀ x, member x b = true ↔ member x a = true ∧ P x

theorem separation (a : Count) (P : Count → Prop) :
    (∃ b, Separates a P b) ↔ ∀ i, member i a = true → P i ∨ ¬P i := by
  constructor
  · rintro ⟨b,h⟩ i m
    cases e : member i b
    · exact .inr (fun p => Bool.false_ne_true (e.symm.trans ((h i).mpr ⟨m,p⟩)))
    exact .inl ((h i).mp e).2
  intro h
  let R := fun i y => (y = next zero ∧ P i) ∨ (y = zero ∧ ¬P i)
  have cover : Covers a R := fun i m => (h i m).elim
    (fun t => ⟨_,.inl ⟨rfl,t⟩⟩) (fun t => ⟨_,.inr ⟨rfl,t⟩⟩)
  obtain ⟨g,k⟩ := choose_values _ _ cover
  refine ⟨restrict a (fun i => agrees (read g i) (next zero)),fun i =>
    (restricted _ _ _).trans ?_⟩
  constructor
  · rintro ⟨m,e⟩
    rcases k i m with q|q
    · exact ⟨m,q.2⟩
    exact (no_zero _ (((agrees_iff _ _).mp e).symm.trans q.1)).elim
  rintro ⟨m,p⟩
  exact ⟨m,(agrees_iff _ _).mpr ((k i m).resolve_right (fun y => y.2 p)).1⟩

theorem unrestricted_separation :
    (∀ a P, ∃ b, Separates a P b) ↔ ∀ Q : Prop, Q ∨ ¬ Q := by
  constructor
  · intro h Q
    have k := (separation (pair zero zero) (fun _ => Q)).mp (h _ _)
    exact k zero ((paired _ _ _).mpr (.inl rfl))
  exact fun h a P => (separation _ _).mpr (fun i _ => h (P i))

end ReasonProblem.Selection
