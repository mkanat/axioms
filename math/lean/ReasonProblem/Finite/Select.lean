import ReasonProblem.Finite.Question

/-! A single numeral answering any prescribed finite run of questions.
A specification by itself does not give a program. -/
namespace ReasonProblem.Selection
open Current Quantity CollectionOrderSyntax Arithmetic
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

def writeFrom (n : Count) (p : Count → Bool) : Count → Count :=
  Attach.iterate (fun _ => zero) (fun old i => front (p i) (old (next i))) n

def select (n : Count) (p : Count → Bool) := writeFrom n p zero

theorem recorded (p : Count → Bool) : ∀ n i j,
    member j (writeFrom n p i) = true ↔ j <ₙ n ∧ p (plus j i) = true := by
  apply Attach.every (fun n => ∀ i j,
    member j (writeFrom n p i) = true ↔ j <ₙ n ∧ p (plus j i) = true)
  · exact fun _ j => ⟨fun h => (not_lt_zero j (smaller h)).elim,
      fun h => (not_lt_zero j h.1).elim⟩
  intro n ih i j
  change member j (front (p i) (writeFrom n p (next i))) = true ↔ _
  rcases split j with rfl|⟨k,rfl⟩
  · rw [start,head_front]
    exact ⟨fun h => ⟨(first _).raise,h⟩,fun h => h.2⟩
  rw [later,rest_front]
  have h := ih (next i) k
  rw [move] at h
  exact h.trans ⟨fun e => ⟨e.1.keep,e.2⟩,fun e => ⟨e.1.drop,e.2⟩⟩

theorem selected (n : Count) (p : Count → Bool) (i : Count) :
    member i (select n p) = true ↔ i <ₙ n ∧ p i = true := by
  have h := recorded p n zero i
  rw [end_plus] at h
  exact h

theorem at_position (p : Count → Bool) {n i : Count} (h : i <ₙ n) :
    member i (select n p) = p i :=
  same_answer ((selected _ _ _).trans ⟨And.right,fun k => ⟨h,k⟩⟩)

theorem unique (a : Count) (p : Count → Bool) (n : Count)
    (inside : ∀ i, i <ₙ n → member i a = p i)
    (outside : ∀ i, n ≤ₙ i → member i a = false) : a = select n p := by
  apply exact_answers
  intro i
  rcases split_order i n with h|h
  · exact (inside i h).trans (at_position p h).symm
  apply same_answer
  exact ⟨fun e => (Bool.false_ne_true ((outside i h).symm.trans e)).elim,
    fun e => (h.not_lt ((selected _ _ _).mp e).1).elim⟩

theorem recover (a : Count) : a = select a (fun i => member i a) :=
  unique _ _ _ (fun _ _ => rfl) (fun _ => past)

end ReasonProblem.Selection

namespace ReasonProblem.Instructions
open Current Quantity Selection CollectionOrderSyntax Script
variable {s : Kind} {p : Value s → Count → Bool} {n : Value s → Count}

abbrev Rule := Kind.give .num .num

def fromAnswers (test : Asks (.both s .num) (fun x => p x.1 x.2)) (bound : Makes s n) :
    Makes s (fun x => select (n x) (p x)) := by
  let row := Loop s Rule
  let input := ((env s Rule).extend .num).withOther (last row .num)
  let b := test.after input
  let call : Code (.both row .num) .num :=
    .fill ((result s Rule).extend .num).code (.step .right)
  let make := push b (written call)
  let step : Code row Rule := .keep make.code
  let base : Code s Rule := .keep .base
  refine ⟨.fill (.repeatOn bound.code base step) .base,?_⟩
  intro x
  let op := fun i y => eval step (x,i,y)
  let stored := Attach.recOn (eval base x) op
  have all : ∀ k i, stored k i = writeFrom k (p x) i := by
    apply Attach.every (fun k => ∀ i, stored k i = writeFrom k (p x) i)
    · exact fun _ => rfl
    intro k ih i
    have h : stored (next k) = op k (stored k) :=
      Attach.continue_at (P := fun _ => Value Rule) _ _ k
    rw [h]
    exact (make.ok ((x,k,stored k),i)).trans
      (congrArg (front (p x i)) (ih (next i)))
  change stored (eval bound.code x) zero = _
  rw [bound.ok]
  exact all _ _

end ReasonProblem.Instructions
