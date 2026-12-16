import ReasonProblem.Rewriting.Slots

/-! Fix a mismatch in two rows of equal depth. Once the correct
name has been inserted, that name occurs in excess. An excess
can always be removed at a place which is still wrong. -/
namespace ReasonProblem.Rewriting
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false
open ReasonSpace ReasonSpace.Paper Term Current Arithmetic Quantity CollectionOrderSyntax

variable {I : Type} {a b c i : I} {t u v w x y : Term I} {n : Count}

variable [DecidableEq I]

def mark (a i : I) := if a = i then next zero else zero

def hits (i : I) : Term I → Count
  | .point a => mark a i
  | .joint x y => hits i x +ₙ hits i y

def wrong : Term I → Term I → Count
  | .point a,.point b => if a = b then zero else next zero
  | .joint x y,.joint s t => wrong x s +ₙ wrong y t
  | .joint _ _,.point _ | .point _,.joint _ _ => zero

theorem Edit.effect (e : Edit a b t u) (i : I) :
    hits i t +ₙ mark b i = hits i u +ₙ mark a i := by
  induction e with
  | leaf => exact commute _ _
  | left _ h =>
    rw [hits,hits,regroup,exchange _ _ (mark b i),h,regroup,exchange (hits i _) _ (mark a i)]
  | right _ h => rw [hits,hits,regroup,h,regroup]

theorem Edit.total (e : Edit a b t u) (f : Edit b a u v) (i : I) :
    hits i t = hits i v := by
  apply plus_cancel (mark b i)
  rw [commute (mark b i),e.effect,f.effect,commute]

theorem Edit.gain (e : Edit a b t u) (d : a ≠ b) : hits b t <ₙ hits b u := by
  have h := e.effect b
  rw [mark,ite_eq_left rfl,mark,ite_eq_right d,end_plus,move,end_plus] at h
  exact ⟨zero,(end_plus _).trans h⟩

theorem repair (h : Level t n) (g : Level v n) :
    t = v ∨ ∃ a b u, a ≠ b ∧ Edit a b t u ∧ wrong u v <ₙ wrong t v := by
  induction t generalizing n v with
  | point i =>
    cases v with
    | point j =>
      by_cases e : i = j
      · exact .inl (congrArg point e)
      refine .inr ⟨i,j,_,e,.leaf,?_⟩
      rw [wrong,wrong,ite_eq_left rfl,ite_eq_right e]
      exact before _
    | joint =>
      obtain ⟨_,d,_⟩ := g
      exact (no_zero _ (d.symm.trans h)).elim
  | joint x y l r =>
    obtain ⟨k,rfl,h₁,h₂⟩ := h
    cases v with
    | point => exact (no_zero _ g).elim
    | joint z w =>
      rcases l h₁ g.halves.1 with e|⟨a,b,u,d,j,o⟩
      · rcases r h₂ g.halves.2 with f|⟨a,b,u,d,j,o⟩
        · exact .inl (congrArg₂ joint e f)
        exact .inr ⟨_,_,_,d,.right j,(le_self _).add_lt o⟩
      exact .inr ⟨_,_,_,d,.left j,o.add (le_self _)⟩

theorem excess (h : Level t n) (g : Level v n) (e : hits b v <ₙ hits b t) (a : I) :
    ∃ u, Edit b a t u ∧ wrong u v ≤ₙ wrong t v := by
  induction t generalizing n v with
  | point i =>
    cases v with
    | point j =>
      rw [hits,hits,mark,mark] at e
      by_cases f : i = b
      · subst i
        by_cases k : j = b
        · subst j
          exact (no_loop _ e).elim
        refine ⟨_,.leaf,?_⟩
        rw [wrong,wrong,ite_eq_right (Ne.symm k)]
        by_cases z : a = j
        · rw [ite_eq_left z]; exact first _
        rw [ite_eq_right z]; exact le_self _
      rw [ite_eq_right f] at e
      exact (not_lt_zero _ e).elim
    | joint =>
      obtain ⟨_,d,_⟩ := g
      exact (no_zero _ (d.symm.trans h)).elim
  | joint x y l r =>
    obtain ⟨k,rfl,h₁,h₂⟩ := h
    cases v with
    | point => exact (no_zero _ g).elim
    | joint z w =>
      rcases split_order (hits b z) (hits b x) with u|u
      · obtain ⟨_,d,o⟩ := l h₁ g.halves.1 u
        exact ⟨_,.left d,o.add (le_self _)⟩
      obtain ⟨_,d,o⟩ := r h₂ g.halves.2 (Lt.of_not_le fun f => (u.add f).not_lt e)
      exact ⟨_,.right d,(le_self _).add o⟩

theorem arrange (h : Level t n) (g : Level v n) (e : ∀ i, hits i t = hits i v) :
    Regroup t v := by
  suffices ∀ k, ∀ x, wrong x v = k → Level x n → (∀ i, hits i x = hits i v) →
      Regroup x v from this _ t rfl h e
  apply descend
  intro k ih x z hx all
  rcases repair hx g with rfl|⟨a,b,u,d,j,o⟩
  · exact .refl _
  obtain ⟨w,f,r⟩ := excess (j.level hx) g ((all b) ▸ j.gain d) a
  exact (j.undo f hx).trans (ih _ (z ▸ r.then_lt o) w rfl (f.level (j.level hx))
    (fun i => (j.total f i).symm.trans (all i)))

end ReasonProblem.Rewriting
