import ReasonProblem.Finite.Laws

/-! An ordered pair of names. Answer no for each step of the first
name, then yes, then give all the answers of the second. -/
namespace ReasonProblem.Selection
open Current Arithmetic Quantity CollectionOrderSyntax
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

def key (x y : Count) := Attach.iterate (front true y) (front false) x

theorem key_left (y : Count) : ∀ x, x <ₙ key x y := by
  apply Attach.every (fun x => x <ₙ key x y)
  · exact (first (twice y)).raise
  intro x ih
  have growth : next (key x y) ≤ₙ twice (key x y) :=
    ((first x).then_lt ih : next zero ≤ₙ key x y).add (le_self (key x y))
  exact ih.keep.then_le growth

theorem key_right (y : Count) : ∀ x, y <ₙ key x y :=
  Attach.every (fun x => y <ₙ key x y) ((le_sum _ _).raise)
    (fun x h => h.then_le (le_sum (key x y) _))

theorem key_unique : ∀ x y u v, key x y = key u v → x = u ∧ y = v := by
  apply Attach.every (fun x => ∀ y u v, key x y = key u v → x = u ∧ y = v)
  · intro y u v e
    rcases split u with rfl|⟨r,rfl⟩
    · exact ⟨rfl,(front_eq (a := true) (b := true) e).2⟩
    exact (Bool.false_ne_true (front_eq (a := true) (b := false) (y := key r v) e).1.symm).elim
  intro x ih y u v e
  rcases split u with rfl|⟨r,rfl⟩
  · exact (Bool.false_ne_true (front_eq (a := false) (b := true) (x := key x y) e).1).elim
  have h := ih y r v (front_eq (a := false) (b := false) (x := key x y) (y := key r v) e).2
  exact ⟨congrArg next h.1,h.2⟩

theorem nonzero_key : ∀ a, a ≠ zero → ∃ x y, key x y = a := by
  apply descend (fun a => a ≠ zero → ∃ x y, key x y = a)
  intro a ih e
  have h := rebuild a
  cases k : head a with
  | true =>
    rw [k] at h
    exact ⟨zero,rest a,h⟩
  | false =>
    rw [k] at h
    have r : rest a ≠ zero := by
      intro q
      rw [q] at h
      exact e h.symm
    have low : rest a <ₙ a := by
      rcases split a with t|⟨i,rfl⟩
      · exact (e t).elim
      exact lt_next.mpr (rest_smaller i)
    obtain ⟨x,y,u⟩ := ih _ low r
    exact ⟨next x,y,(congrArg (front false) u).trans h⟩

end ReasonProblem.Selection

namespace ReasonProblem.Instructions
open Current Selection Script
variable {s : Kind} {m n : Value s → Count}

def couple (a : Makes s m) (b : Makes s n) : Makes s (fun x => key (m x) (n x)) :=
  iterateFor (t := .num) (step := fun _ => front false) a
    (push (givenAnswer _ true) b) (double (result _ _))

end ReasonProblem.Instructions
