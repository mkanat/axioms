import Std

/-! Part I. Read the comparisons cyclically as AB vs BC, BC vs CA, CA vs AB.
A left preference is `lt`. A mutualCount preference appears as adjacent opposite signs. -/

namespace Inference.Three

open Ordering

abbrev Sheet := Ordering × Ordering × Ordering

def sheet (x y z : Nat) : Sheet := (compare x y, compare y z, compare z x)

def equality (a b c : Ordering) : Prop := a = eq → b = c.swap

def favor (a b c : Ordering) : Prop :=
  (a = lt → b = gt ∨ c = gt) ∧ (a = gt → b = lt ∨ c = lt)

def rules (s : Sheet) : Prop :=
  let (a, b, c) := s
  equality a b c ∧ equality b c a ∧ equality c a b ∧
    favor a b c ∧ favor b c a ∧ favor c a b

instance (s : Sheet) : Decidable (rules s) := by
  unfold rules equality favor
  exact inferInstance

theorem sound (x y z : Nat) : rules (sheet x y z) := by
  simp only [rules, equality, favor, sheet, Nat.compare_eq_ite_lt]
  grind [Ordering.swap]

/-- Rank each side by how many of the other two are strictly shorter. -/
def rank (a b : Ordering) := (if a = gt then 1 else 0) + (if b = lt then 1 else 0)

theorem reconstruct (a b c : Ordering) (h : rules (a,b,c)) :
    sheet (rank a c) (rank b a) (rank c b) = (a,b,c) := by
  cases a <;> cases b <;> cases c <;> revert h <;> decide

theorem complete (s : Sheet) : rules s ↔ ∃ x y z, sheet x y z = s := by
  obtain ⟨a,b,c⟩ := s
  exact ⟨fun h => ⟨_, _, _, reconstruct a b c h⟩, by
    rintro ⟨x,y,z,h⟩
    rw [← h]
    exact sound x y z⟩

def ties (a b c : Ordering) := [a,b,c].count eq

def mutualCount (a b c : Ordering) :=
  [(a,b),(b,c),(c,a)].count (gt,lt)

theorem consequences (a b c : Ordering) (h : rules (a,b,c)) :
    (ties a b c = 0 ∨ ties a b c = 1 ∨ ties a b c = 3) ∧
    (ties a b c = 0 → mutualCount a b c = 1) ∧
    ¬(a = lt ∧ b = lt ∧ c = lt) ∧ ¬(a = gt ∧ b = gt ∧ c = gt) := by
  cases a <;> cases b <;> cases c <;> revert h <;> decide

def completions (a : Ordering) : List (Ordering × Ordering) :=
  ([lt, eq, gt].flatMap fun b => [lt, eq, gt].map fun c => (b,c)).filter
    fun (b,c) => decide (rules (a,b,c))

theorem tables :
    completions eq = [(lt,gt),(eq,eq),(gt,lt)] ∧
    completions lt = [(lt,gt),(eq,gt),(gt,lt),(gt,eq),(gt,gt)] ∧
    (completions lt).length + (completions eq).length + (completions gt).length = 13 := by
  decide

/-- Part V. A strict cycle around the four sides passes all four triple
checks if both diagonals are longer than every side. The side comparisons
read AB < BC < CD < DA < AB. -/
theorem local_checks_insufficient :
    rules (.lt,.lt,.gt) ∧
    ¬ ∃ ab bc cd da : Nat, ab < bc ∧ bc < cd ∧ cd < da ∧ da < ab := by
  refine ⟨by decide,?_⟩
  rintro ⟨_,_,_,_,_,_,_,_⟩
  omega

end Inference.Three
