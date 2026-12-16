import ReasonProblem.Finite.Select

/-! Search and quantification through a supplied bound. The default
answer is harmless because success is tested separately. -/
namespace ReasonProblem.Selection
open Current Arithmetic Quantity CollectionOrderSyntax
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

def find (n : Count) (p : Count → Bool) :=
  Attach.recOn zero (fun i old => if p i then i else old) n

theorem found (p : Count → Bool) : ∀ n,
    (∃ i, i <ₙ n ∧ p i = true) → find n p <ₙ n ∧ p (find n p) = true := by
  apply Attach.every (fun n =>
    (∃ i, i <ₙ n ∧ p i = true) → find n p <ₙ n ∧ p (find n p) = true)
  · exact fun ⟨i,h,_⟩ => (not_lt_zero i h).elim
  intro n ih ex
  have t : find (next n) p = if p n then n else find n p :=
    Attach.continue_at (P := fun _ => Count) _ _ n
  cases e : p n with
  | true =>
    rw [t,ite_eq_left e]
    exact ⟨before _,e⟩
  | false =>
    rw [t,ite_eq_right (fun h => Bool.false_ne_true (e.symm.trans h))]
    obtain ⟨i,h,k⟩ := ex
    rcases (lt_next.mp h).cases with rfl|l
    · exact (Bool.false_ne_true (e.symm.trans k)).elim
    have yes := ih ⟨i,l,k⟩
    exact ⟨yes.1.then_le (le_next _),yes.2⟩

def someBefore (n : Count) (p : Count → Bool) :=
  less (find n p) n && p (find n p)

theorem some_iff (n : Count) (p : Count → Bool) :
    someBefore n p = true ↔ ∃ i, i <ₙ n ∧ p i = true := by
  apply (both_iff _ _).trans
  exact ⟨fun h => ⟨_,(less_iff _ _).mp h.1,h.2⟩,fun h =>
    ⟨(less_iff _ _).mpr (found p n h).1,(found p n h).2⟩⟩

def allBefore (n : Count) (p : Count → Bool) :=
  !someBefore n (fun i => !(p i))

theorem all_iff (n : Count) (p : Count → Bool) :
    allBefore n p = true ↔ ∀ i, i <ₙ n → p i = true := by
  apply (negate_iff _).trans
  constructor
  · intro h i k
    cases e : p i
    · exact (h ((some_iff _ _).mpr ⟨i,k,(negate_iff _).mpr
        (fun w => Bool.false_ne_true (e.symm.trans w))⟩)).elim
    · rfl
  intro h k
  obtain ⟨i,g,b⟩ := (some_iff _ _).mp k
  exact (negate_iff _).mp b (h i g)

def someIn (a : Count) (p : Count → Bool) :=
  someBefore a (fun i => member i a && p i)

def allIn (a : Count) (p : Count → Bool) :=
  allBefore a (fun i => !(member i a) || p i)

theorem some_in (a : Count) (p : Count → Bool) :
    someIn a p = true ↔ ∃ i, member i a = true ∧ p i = true := by
  apply (some_iff _ _).trans
  exact ⟨fun ⟨i,_,h⟩ => ⟨i,(both_iff _ _).mp h⟩,fun ⟨i,h,k⟩ =>
    ⟨i,smaller h,(both_iff _ _).mpr ⟨h,k⟩⟩⟩

theorem all_in (a : Count) (p : Count → Bool) :
    allIn a p = true ↔ ∀ i, member i a = true → p i = true := by
  apply (all_iff _ _).trans
  constructor
  · intro h i hi
    exact ((one_iff _ _).mp (h i (smaller hi))).resolve_left (fun k => (negate_iff _).mp k hi)
  intro h i _
  apply (one_iff _ _).mpr
  cases e : member i a
  · exact .inl rfl
  exact .inr (h _ e)

end ReasonProblem.Selection

namespace ReasonProblem.Instructions
open Current Quantity Selection CollectionOrderSyntax Script
variable {s : Kind} {p : Value s → Count → Bool} {n : Value s → Count}

abbrev CheckedAt (s : Kind) (p : Value s → Count → Bool) :=
  Asks (.both s .num) (fun x => p x.1 x.2)

def search (a : Makes s n) (test : CheckedAt s p) :
    Makes s (fun x => Selection.find (n x) (p x)) :=
  repeatFor (t := .num) (step := fun x i z => if p x i then i else z) a (value s zero)
    (conditional (test.after ((env s .num).withOther (index s .num)))
      (index s .num) (result s .num))

def anyBefore (a : Makes s n) (test : CheckedAt s p) :
    Asks s (fun x => someBefore (n x) (p x)) :=
  and (lt (search a test) a) (test.after ((use s).withOther (search a test)))

def everyBefore (a : Makes s n) (test : CheckedAt s p) :
    Asks s (fun x => allBefore (n x) (p x)) :=
  negate (anyBefore (p := fun x i => !(p x i)) a (negate test))

def anyIn (a : Makes s n) (test : CheckedAt s p) :
    Asks s (fun x => someIn (n x) (p x)) :=
  anyBefore (p := fun x i => member i (n x) && p x i) a
    (and (inspect (last s .num) (a.extend .num)) test)

def everyIn (a : Makes s n) (test : CheckedAt s p) :
    Asks s (fun x => allIn (n x) (p x)) :=
  everyBefore (p := fun x i => !(member i (n x)) || p x i) a
    (or (negate (inspect (last s .num) (a.extend .num))) test)

end ReasonProblem.Instructions
