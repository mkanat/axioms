import ReasonProblem.Rewriting.Recognize

/-! Decisions are about the written names. An assignment of distinct
current individuals to those names needs no procedure to decide
equality for the individuals, even for reflection of regrouping. -/
namespace ReasonProblem.Rewriting
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false
open ReasonSpace ReasonSpace.Paper Term Current Arithmetic Quantity CollectionOrderSyntax

variable {I : Type} {a b c i : I} {t u v w x y : Term I} {n : Count}

open Ratio CollectionRatioSyntax
variable {J : Type}
def put (f : I → J) (t : Term I) := fill (fun i => point (f i)) t

theorem apply_to (f : I → J) (e : Regroup t u) : Regroup (put f t) (put f u) := by
  induction e with
  | refl => exact .refl _
  | symm _ ih => exact ih.symm
  | trans _ _ p q => exact p.trans q
  | inside _ _ p q => exact .inside p q
  | keep => exact .keep _
  | swap => exact .swap _ _
  | exchange => exact .exchange _ _ _ _

theorem raise_occurrence (f : I → J) (h : Occurs i t) : Occurs (f i) (put f t) := by
  induction t with
  | point => exact congrArg f h
  | joint _ _ a b => exact Or.imp a b h

theorem lower_occurrence (f : I → J) {j : J} (h : Occurs j (put f t)) :
    ∃ i, Occurs i t ∧ f i = j := by
  induction t with
  | point => exact ⟨_,rfl,h⟩
  | joint _ _ l r =>
    rcases h with a|a
    · obtain ⟨_,k,e⟩ := l a
      exact ⟨_,.inl k,e⟩
    obtain ⟨_,k,e⟩ := r a
    exact ⟨_,.inr k,e⟩

variable {f : I → J}
def Distinct (f : I → J) := ∀ {a b}, f a = f b → a = b

theorem three_names (d : Distinct f) :
    Three (put f x) (put f y) (put f t) ↔ Three x y t := by
  constructor
  · rintro ⟨_,p,_,q,_,r,h,k,g⟩
    obtain ⟨_,a,rfl⟩ := lower_occurrence f (t := x) p
    obtain ⟨_,b,rfl⟩ := lower_occurrence f (t := y) q
    obtain ⟨_,c,rfl⟩ := lower_occurrence f (t := t) r
    exact ⟨_,a,_,b,_,c,mt (congrArg f) h,mt (congrArg f) k,mt (congrArg f) g⟩
  rintro ⟨_,a,_,b,_,c,h,k,g⟩
  exact ⟨_,raise_occurrence f a,_,raise_occurrence f b,_,raise_occurrence f c,
    mt d h,mt d k,mt d g⟩

variable [DecidableEq I]

theorem realizes (f : I → J) (t : Term I) (i : I) :
    Shows (f i) (put f t) (portion i t) := by
  induction t with
  | point j =>
    rw [portion,mark]
    by_cases e : j = i
    · rw [ite_eq_left e]
      exact .inl ⟨congrArg f e,Ratio.refl _⟩
    rw [ite_eq_right e]
    exact .inr (Ratio.refl _)
  | joint _ _ a b => exact a.join b

theorem estimation (d : Distinct f) {s : Ratio} (h : Shows (f i) (put f t) s) :
    s ≤ᵣ portion i t := by
  induction t generalizing s with
  | point j =>
    rcases h with ⟨e,k⟩|g
    · rw [portion,mark,ite_eq_left (d e)]
      exact k
    exact g.chain (bottom _)
  | joint _ _ l r =>
    obtain ⟨_,_,p,q,e⟩ := h
    exact e.chain (Shows.monotone (l p) (r q))

theorem reflect (d : Distinct f) (e : Regroup (put f x) (put f y)) : Regroup x y :=
  complete fun i => ⟨estimation d ((Shows.respects e).mp (realizes f x i)),
    estimation d ((Shows.respects e).mpr (realizes f y i))⟩

theorem legal_names (d : Distinct f) (t : Term I) : Legal (put f t) ↔ Legal t := by
  induction t with
  | point j => exact ⟨fun _ => .single _,fun _ => .single _⟩
  | joint _ _ a b =>
    exact (branch _ _).trans ((and_congr a (and_congr b
      (not_congr ⟨reflect d,apply_to f⟩))).trans (branch _ _).symm)

theorem accepted (d : Distinct f) (x y t : Term I) :
    allowed x y t = true ↔ Permitted (put f x) (put f y) (put f t) := by
  have ne (a b : Term I) : (¬Regroup a b) ↔ ¬Regroup (put f a) (put f b) :=
    not_congr ⟨apply_to f, reflect d⟩
  apply ((allowed_iff _ _ _).trans (checks _ _ _)).trans
  apply Iff.trans _ (checks _ _ _).symm
  exact and_congr
    (and_congr (legal_names d _).symm (and_congr (legal_names d _).symm (legal_names d _).symm))
    (and_congr (and_congr (ne _ _) (and_congr (ne _ _) (ne _ _))) (three_names d).symm)

omit [DecidableEq I] in
theorem written (f : I → J) (a b : I) : ∀ n, put f (useAt a b n) = useAt (f a) (f b) n :=
  Attach.every _ rfl fun _ h => congrArg (joint (point (f a))) h

theorem reads (d : Distinct f) (ab : a ≠ b) (t : Term I) (n : Count) :
    accepts a b t = some n ↔ Legal (put f t) ∧ Regroup (put f t) (useAt (f a) (f b) n) := by
  apply (accepts_iff ab t n).trans
  rw [← written]
  exact and_congr (legal_names d t).symm ⟨apply_to f,reflect d⟩

end ReasonProblem.Rewriting
