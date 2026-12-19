import ReasonProblem.Rules.Range

/-! The previous bound can be made exact. Search over pairs of
finite rows, then find the earliest length which settles every answer. -/
namespace ReasonProblem.BinaryRule
open Current Arithmetic Quantity CollectionOrderSyntax Selection Instructions Script Observe
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

def sufficient (p : Task) (n k : Count) :=
  ∀ f g, Binary f → Binary g → Agree k f g → atInput p n f = atInput p n g

theorem enough (p : Task) (n : Count) : sufficient p n (eval (modulus p) n) :=
  fun _ _ h _ e => uniform p n h e

def sameTo (k a b : Count) :=
  allBefore k (fun i => agrees (row a i) (row b i))

theorem same_to (k a b : Count) : sameTo k a b = true ↔ Agree k (row a) (row b) :=
  (all_iff _ _).trans ⟨fun h i g => (agrees_iff _ _).mp (h i g),
    fun h i g => (agrees_iff _ _).mpr (h i g)⟩

def testRows (p : Task) (n k a b : Count) :=
  !(sameTo k a b) || agrees (sample p n a) (sample p n b)

theorem test_iff (p : Task) (n k a b : Count) :
    testRows p n k a b = true ↔ (Agree k (row a) (row b) → sample p n a = sample p n b) := by
  apply (one_iff _ _).trans
  constructor
  · intro t e
    exact (agrees_iff _ _).mp (t.resolve_left fun h => (negate_iff _).mp h ((same_to _ _ _).mpr e))
  intro h
  cases e : sameTo k a b
  · exact .inl rfl
  exact .inr ((agrees_iff _ _).mpr (h ((same_to _ _ _).mp e)))

def passes (p : Task) (n k : Count) :=
  allBefore (next (lastRow p n)) (fun a =>
    allBefore (next (lastRow p n)) (testRows p n k a))

theorem necessary {p : Task} {n k : Count} (h : sufficient p n k) : passes p n k = true :=
  (all_iff _ _).mpr fun a _ => (all_iff _ _).mpr fun b _ =>
    (test_iff _ _ _ _ _).mpr (h _ _ (binary_row a) (binary_row b))

theorem passes_iff (p : Task) (n k : Count) : passes p n k = true ↔ sufficient p n k := by
  refine ⟨?_,necessary⟩
  intro h f g hf hg e
  let m := eval (modulus p) n
  rcases split_order k m with l|l
  · let a := initialRow m f
    let b := initialRow m g
    have t : testRows p n k a b = true :=
      (all_iff _ _).mp ((all_iff _ _).mp h a (lt_next.mpr (initialRow_le _ _))) b
        (lt_next.mpr (initialRow_le _ _))
    have u := initialRow_agrees m hf
    have v := initialRow_agrees m hg
    have agree : Agree k (row a) (row b) :=
      fun i d => (u i (d.then_le l.le)).symm.trans ((e i d).trans (v i (d.then_le l.le)))
    exact (uniform p n hf u).trans (((test_iff _ _ _ _ _).mp t agree).trans
      (uniform p n hg v).symm)
  exact uniform p n hf (fun i t => e i (t.then_le l))

def earliest (q : Count → Bool) :=
  Attach.recOn zero (fun i j => if q j then j else next i)

theorem first_ok (q : Count → Bool) : ∀ n, earliest q n ≤ₙ n ∧
    ∀ i, q i = true → earliest q n ≤ₙ i ∧ (i ≤ₙ n → q (earliest q n) = true) := by
  apply Attach.every (fun n => earliest q n ≤ₙ n ∧
    ∀ i, q i = true → earliest q n ≤ₙ i ∧ (i ≤ₙ n → q (earliest q n) = true))
  · exact ⟨le_self _,fun _ h => ⟨first _,fun k => (congrArg q (zero_iff k)).symm.trans h⟩⟩
  intro n ih
  have u : earliest q (next n) = if q (earliest q n) then earliest q n else next n :=
    Attach.continue_at (P := fun _ => Count) _ _ n
  rw [u]
  cases e : q (earliest q n)
  · refine ⟨le_self _,?_⟩
    intro i h
    have g : n <ₙ i := (split_order _ _).resolve_right
      (fun d => Bool.false_ne_true (e.symm.trans ((ih.2 i h).2 d)))
    exact ⟨g,fun l => (Le.same g l).symm ▸ h⟩
  exact ⟨ih.1.chain (le_next _),fun i h => ⟨(ih.2 i h).1,fun _ => e⟩⟩

def shortest (p : Task) (n : Count) :=
  earliest (passes p n) (eval (modulus p) n)

theorem exact_bound (p : Task) (n k : Count) :
    sufficient p n k ↔ shortest p n ≤ₙ k := by
  let m := eval (modulus p) n
  have law := first_ok (passes p n) m
  have t := (passes_iff _ _ _).mp ((law.2 m (necessary (enough p n))).2 (le_self _))
  exact ⟨fun h => (law.2 _ (necessary h)).1,fun h f g a b e =>
    t f g a b (fun i d => e i (d.then_le h))⟩

end ReasonProblem.BinaryRule

namespace ReasonProblem.BinaryRule
open Current Quantity CollectionOrderSyntax Selection Instructions Script Observe
variable {s : Kind} {m a b n : Value s → Count}

def sameProgram (k : Makes s m) (l : Makes s a) (r : Makes s b) :
    Asks s (fun x => sameTo (m x) (a x) (b x)) :=
  everyBefore (p := fun x i => agrees (row (a x) i) (row (b x) i)) k
    (eq (numeral (inspect (last _ .num) (l.extend .num)))
      (numeral (inspect (last _ .num) (r.extend .num))))

def testProgram (p : Task) (x : Makes s n) (k : Makes s m) (l : Makes s a) (r : Makes s b) :
    Asks s (fun u => testRows p (n u) (m u) (a u) (b u)) :=
  or (negate (sameProgram k l r)) (eq ((evaluate p).after (x.withOther l))
    ((evaluate p).after (x.withOther r)))

def passesProgram (p : Task) (x : Makes s n) (k : Makes s m) :
    Asks s (fun u => passes p (n u) (m u)) :=
  let bound := more ((listEnd p).after x)
  everyBefore (s := s) (p := fun u a =>
    allBefore (next (lastRow p (n u))) (testRows p (n u) (m u) a)) bound
    (everyBefore (s := .both s .num) (p := fun u => testRows p (n u.1) (m u.1) u.2)
      (bound.extend .num) (testProgram p ((x.extend .num).extend .num)
        ((k.extend .num).extend .num) ((last s .num).extend .num) (last _ .num)))

def leastProgram (p : Task) : Makes .num (shortest p) :=
  repeatFor (s := .num) (t := .num)
    (step := fun x i j => if passes p x j then j else next i)
    (written (modulus p)) (value .num zero)
    (conditional (passesProgram p (env .num .num) (result .num .num))
      (result .num .num) (more (index .num .num)))

def writtenSuffices (p : Task) (n k : Count) :=
  ∀ a b : Code .num .num, Binary (eval a) → Binary (eval b) →
    Agree k (eval a) (eval b) → atInput p n (eval a) = atInput p n (eval b)

theorem same_requirement (p : Task) (n k : Count) :
    writtenSuffices p n k ↔ sufficient p n k := by
  refine ⟨?_,fun h _ _ => h _ _⟩
  intro h
  apply (passes_iff _ _ _).mp
  refine (all_iff _ _).mpr fun i _ => (all_iff _ _).mpr fun j _ => (test_iff _ _ _ _ _).mpr ?_
  intro e
  have u := h (rowCode i) (rowCode j) (rowCode_binary i) (rowCode_binary j)
    (fun m l => (rowCode_at i m).trans ((e m l).trans (rowCode_at j m).symm))
  exact (ext p n (rowCode_at i)).symm.trans (u.trans (ext p n (rowCode_at j)))

theorem exact_run (p : Task) (n k : Count) :
    writtenSuffices p n k ↔ content (run (leastProgram p).code (.num n)).1 ≤ₙ k := by
  rw [Script.answer,(leastProgram p).ok]
  exact (same_requirement _ _ _).trans (exact_bound _ _ _)

end ReasonProblem.BinaryRule
