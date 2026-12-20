import ReasonProblem.Rewriting.Compare

/-! After substitution, check every proposed pairing, every required
difference and a choice of three distinct contributing names.
A role is a piece of the writing, never an imaginary participant. -/
namespace ReasonProblem.Rewriting
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false
open ReasonSpace ReasonSpace.Paper Term Current Arithmetic Quantity CollectionOrderSyntax

variable {I : Type} {a b c i : I} {t u v w x y : Term I} {n : Count}

def Three (p x y : Term I) :=
  ∃ i, Occurs i p ∧ ∃ j, Occurs j x ∧ ∃ k, Occurs k y ∧ i ≠ j ∧ i ≠ k ∧ j ≠ k

/-- Constructing the three participants also requires legal spellings. -/
def Permitted (p x y : Term I) :=
  Legal p ∧ Legal x ∧ Legal y ∧ ReasonSpace.Paper.Permitted p x y

theorem checks (p x y : Term I) :
    Permitted p x y ↔ (Legal p ∧ Legal x ∧ Legal y) ∧
      (¬Regroup p x ∧ ¬Regroup p y ∧ ¬Regroup x y) ∧ Three p x y := by
  constructor
  · rintro ⟨a,b,c,d,e,f,i,j,k,l,m,n,h⟩
    exact ⟨⟨a,b,c⟩,⟨d,e,f⟩,i,l,j,m,k,n,h⟩
  rintro ⟨⟨a,b,c⟩,⟨d,e,f⟩,i,l,j,m,k,n,h⟩
  exact ⟨a,b,c,d,e,f,i,j,k,l,m,n,h⟩

theorem reps {p x y p' x' y' : Term I}
    (a : Regroup p p') (b : Regroup x x') (c : Regroup y y') :
    Three p x y ↔ Three p' x' y' :=
  exists_congr fun i => and_congr (path a i)
    (exists_congr fun j => and_congr (path b j)
      (exists_congr fun k => and_congr (path c k) Iff.rfl))

theorem sides (f : Regroup t x) (g : Regroup u y) : Regroup t u ↔ Regroup x y :=
  ⟨fun e => f.symm.trans (e.trans g),fun e => f.trans (e.trans g.symm)⟩

def three [DecidableEq I] (p x y : Term I) :=
  scan (fun i => scan (fun j => scan (fun k =>
    decide (i ≠ j ∧ i ≠ k ∧ j ≠ k)) y) x) p

theorem three_iff [DecidableEq I] (p x y : Term I) : three p x y = true ↔ Three p x y := by
  apply (scan_iff _ _).trans
  apply exists_congr
  intro i
  apply and_congr Iff.rfl
  apply (scan_iff _ _).trans
  apply exists_congr
  intro j
  apply and_congr Iff.rfl
  apply (scan_iff _ _).trans
  exact exists_congr fun _ => and_congr Iff.rfl ⟨of_decide_eq_true,decide_eq_true⟩

def allowed [DecidableEq I] (p x y : Term I) :=
  (legal p && (legal x && legal y)) &&
    ((!equivalent p x && (!equivalent p y && !equivalent x y)) && three p x y)

theorem apart [DecidableEq I] (x y : Term I) :
    (!equivalent x y) = true ↔ ¬Regroup x y :=
  (negate_iff _).trans (not_congr (equivalent_iff x y))

theorem allowed_iff [DecidableEq I] (p x y : Term I) :
    allowed p x y = true ↔ Permitted p x y :=
  Iff.trans ((both_iff _ _).trans (and_congr
    ((both_iff _ _).trans (and_congr (legal_iff _)
      ((both_iff _ _).trans (and_congr (legal_iff _) (legal_iff _)))))
    ((both_iff _ _).trans (and_congr
      ((both_iff _ _).trans (and_congr (apart _ _)
        ((both_iff _ _).trans (and_congr (apart _ _) (apart _ _)))))
      (three_iff p x y))))) (checks p x y).symm

variable {J K : Type} {σ τ : I → Term J}

def fill (σ : I → Term J) (t : Term I) := t.eval joint σ

theorem identity (t : Term I) : fill point t = t := by
  induction t with
  | point => rfl
  | joint _ _ a b => exact congrArg₂ joint a b

theorem compose (σ : I → Term J) (τ : J → Term K) (t : Term I) :
    fill τ (fill σ t) = fill (fun i => fill τ (σ i)) t := by
  induction t with
  | point => rfl
  | joint _ _ a b => exact congrArg₂ joint a b

theorem substitute (e : ∀ i, Regroup (σ i) (τ i)) (t : Term I) :
    Regroup (fill σ t) (fill τ t) := by
  induction t with
  | point i => exact e i
  | joint _ _ l r => exact .inside l r

theorem preserves (l : ∀ i, Legal (σ i) ↔ Legal (τ i))
    (e : ∀ i, Regroup (σ i) (τ i)) (t : Term I) : Legal (fill σ t) ↔ Legal (fill τ t) := by
  induction t with
  | point i => exact l i
  | joint x y u v =>
    exact (branch _ _).trans ((and_congr u (and_congr v
      (not_congr (sides (substitute e x) (substitute e y))))).trans (branch _ _).symm)

theorem preserved (l : ∀ i, Legal (σ i) ↔ Legal (τ i))
    (e : ∀ i, Regroup (σ i) (τ i)) (p x y : Term I) :
    Permitted (fill σ p) (fill σ x) (fill σ y) ↔ Permitted (fill τ p) (fill τ x) (fill τ y) :=
  have a := substitute e p
  have b := substitute e x
  have c := substitute e y
  (checks _ _ _).trans ((and_congr (and_congr (preserves l e p) (and_congr (preserves l e x) (preserves l e y)))
    (and_congr (and_congr (not_congr (sides a b))
      (and_congr (not_congr (sides a c)) (not_congr (sides b c)))) (reps a b c))).trans (checks _ _ _).symm)

theorem answers [DecidableEq J] (l : ∀ i, Legal (σ i) ↔ Legal (τ i))
    (e : ∀ i, Regroup (σ i) (τ i)) (p x y : Term I) :
    allowed (fill σ p) (fill σ x) (fill σ y) = allowed (fill τ p) (fill τ x) (fill τ y) :=
  same_answer ((allowed_iff _ _ _).trans ((preserved l e p x y).trans (allowed_iff _ _ _).symm))

end ReasonProblem.Rewriting
