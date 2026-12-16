import ReasonProblem.Finite.Search

/-! Finite membership laws on numeral descriptions. In particular, a
subselection has a name no larger than the name of the original selection. -/
namespace ReasonProblem.Selection
open Current Quantity CollectionOrderSyntax Arithmetic
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

def restrict (a : Count) (p : Count → Bool) := select a (fun i => member i a && p i)

theorem restricted (a : Count) (p : Count → Bool) (i : Count) :
    member i (restrict a p) = true ↔ member i a = true ∧ p i = true :=
  (selected _ _ _).trans ⟨fun h => (both_iff _ _).mp h.2,
    fun h => ⟨smaller h.1,(both_iff _ _).mpr h⟩⟩

def insert (x a : Count) := select (plus (next x) a) (fun i => agrees i x || member i a)

theorem inserted (x a i : Count) :
    member i (insert x a) = true ↔ i = x ∨ member i a = true := by
  apply (selected _ _ _).trans
  constructor
  · exact fun h => ((one_iff _ _).mp h.2).imp (agrees_iff _ _).mp id
  rintro (rfl|h)
  · exact ⟨le_sum _ _,(one_iff _ _).mpr (.inl ((agrees_iff _ _).mpr rfl))⟩
  exact ⟨(smaller h).then_le (le_sum_right _ _),(one_iff _ _).mpr (.inr h)⟩

def pair (x y : Count) := insert x (insert y zero)
theorem paired (x y i : Count) : member i (pair x y) = true ↔ i = x ∨ i = y :=
  (inserted _ _ _).trans ⟨fun h => h.imp id (fun k =>
    ((inserted _ _ _).mp k).resolve_right (fun t => not_lt_zero _ (smaller t))),
    fun h => h.imp id (fun e => (inserted _ _ _).mpr (.inl e))⟩

def union (a : Count) := select a (fun i => someIn a (fun b => member i b))

theorem in_union (a i : Count) :
    member i (union a) = true ↔ ∃ b, member b a = true ∧ member i b = true := by
  apply (selected _ _ _).trans
  exact ⟨fun h => (some_in _ _).mp h.2,fun ⟨b,h,k⟩ =>
    ⟨(smaller k).then_le (smaller h).le,(some_in _ _).mpr ⟨b,h,k⟩⟩⟩

def subset (a b : Count) := allIn a (fun i => member i b)
theorem subset_iff (a b : Count) :
    subset a b = true ↔ ∀ i, member i a = true → member i b = true := all_in _ _

theorem subset_le : ∀ b a, subset a b = true → a ≤ₙ b := by
  apply descend (fun b => ∀ a, subset a b = true → a ≤ₙ b)
  intro b ih a h
  have sub := (subset_iff _ _).mp h
  rcases split b with rfl|⟨k,rfl⟩
  · have e : a = zero := exact_answers (fun i => same_answer ⟨sub i,
      fun m => (not_lt_zero _ (smaller m)).elim⟩)
    rw [e]
    exact le_self _
  have d := ih _ (lt_next.mpr (rest_smaller k)) (rest a)
    ((subset_iff _ _).mpr fun i m => (later i _).symm.trans
      (sub (next i) ((later i _).trans m)))
  have high : head a = true → head (next k) = true := sub zero
  have e := rebuild a
  have q := rebuild (next k)
  apply show front (head a) (rest a) ≤ₙ front (head (next k)) (rest (next k)) →
      a ≤ₙ next k from fun t => by rw [e,q] at t; exact t
  cases h₁ : head a with
  | false => exact (d.add d).chain (front_min _ _)
  | true =>
    rw [high h₁]
    exact (d.add d).raise

def power (a : Count) := select (next a) (fun b => subset b a)

theorem in_power (a b : Count) :
    member b (power a) = true ↔ ∀ i, member i b = true → member i a = true :=
  (selected _ _ _).trans ⟨fun h => (subset_iff _ _).mp h.2,
    fun h => ⟨lt_next.mpr (subset_le _ _ ((subset_iff _ _).mpr h)),(subset_iff _ _).mpr h⟩⟩

theorem foundation {a : Count} (h : ∃ i, member i a = true) :
    ∃ i, member i a = true ∧ ∀ j, member j i = true → ¬member j a = true := by
  have pick : ∀ i, member i a = true →
      ∃ k, member k a = true ∧ ∀ j, member j k = true → ¬member j a = true := by
    apply induction (fun i => member i a = true →
      ∃ k, member k a = true ∧ ∀ j, member j k = true → ¬member j a = true)
    intro i ih ia
    cases e : someIn i (fun j => member j a)
    · exact ⟨i,ia,fun j g k =>
        Bool.false_ne_true (e.symm.trans ((some_in _ _).mpr ⟨j,g,k⟩))⟩
    obtain ⟨j,g,k⟩ := (some_in _ _).mp e
    exact ih j g k
  exact h.elim pick

/-- Closure even under this one rule is impossible for a nonempty selection. -/
theorem no_infinity (a : Count) (start : ∃ i, member i a = true)
    (step : ∀ i, member i a = true → member (insert i i) a = true) : False := by
  have grow : ∀ n, ∃ i, n ≤ₙ i ∧ member i a = true := by
    apply Attach.every (fun n => ∃ i, n ≤ₙ i ∧ member i a = true)
    · obtain ⟨i,h⟩ := start
      exact ⟨i,first _,h⟩
    rintro n ⟨i,k,h⟩
    exact ⟨_,k.then_lt (smaller ((inserted i i i).mpr (.inl rfl))),step i h⟩
  obtain ⟨_,k,h⟩ := grow a
  exact k.not_lt (smaller h)

end ReasonProblem.Selection

namespace ReasonProblem.Instructions
open Current Quantity Selection CollectionOrderSyntax Script
variable {s : Kind} {m n : Value s → Count} {p : Value s → Count → Bool}

def filter (a : Makes s n) (test : CheckedAt s p) :
    Makes s (fun x => restrict (n x) (p x)) :=
  fromAnswers (p := fun x i => member i (n x) && p x i)
    (and (inspect (last s .num) (a.extend .num)) test) a

def adjoin (i : Makes s m) (a : Makes s n) :
    Makes s (fun x => Selection.insert (m x) (n x)) :=
  fromAnswers (p := fun x j => agrees j (m x) || member j (n x))
    (or (eq (last s .num) (i.extend .num)) (inspect (last s .num) (a.extend .num)))
    (add (more i) a)

def two (i : Makes s m) (j : Makes s n) : Makes s (fun x => pair (m x) (n x)) :=
  adjoin i (adjoin j (value s zero))

def unite (a : Makes s n) : Makes s (fun x => Selection.union (n x)) :=
  fromAnswers (p := fun x i => someIn (n x) (fun b => member i b))
    (anyIn (s := .both s .num) (p := fun x b => member x.2 b) (a.extend .num)
      (inspect ((last s .num).extend .num) (last _ .num))) a

def contained (a : Makes s m) (b : Makes s n) : Asks s (fun x => subset (m x) (n x)) :=
  everyIn (p := fun x i => member i (n x)) a
    (inspect (last s .num) (b.extend .num))

def allSelections (a : Makes s n) : Makes s (fun x => power (n x)) :=
  fromAnswers (p := fun x b => subset b (n x))
    (contained (last s .num) (a.extend .num)) (more a)

end ReasonProblem.Instructions
