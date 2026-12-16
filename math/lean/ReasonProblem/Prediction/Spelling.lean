import ReasonProblem.Prediction.Split
import ReasonProblem.Rewriting.Labels

/-! A numeral for each *spelling* over the three roles, including
illegal attempts at pairing. A pair code is larger than either
argument, so any call on a child has a smaller input. -/
namespace ReasonProblem.Prediction
open Current Arithmetic Quantity CollectionOrderSyntax Selection Script Written Instructions
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

open ReasonSpace Term Rewriting

abbrev Word := Term Label
def firstName := zero
def secondName := next zero
def thirdName := next (next zero)

def markName : Label → Count
  | some false => firstName
  | some true => secondName
  | none => thirdName

def join (l r : Count) := next (next (key l r))

def number : Word → Count
  | point i => markName i
  | joint x y => join (number x) (number y)

theorem left_lt (l r : Count) : l <ₙ join l r :=
  (key_left r l).then_le ((le_next _).chain (le_next _))

theorem right_lt (l r : Count) : r <ₙ join l r :=
  (key_right r l).then_le ((le_next _).chain (le_next _))

theorem every_input : ∀ n, ∃ w, number w = n := by
  apply descend (fun n => ∃ w, number w = n)
  intro n ih
  rcases split n with rfl|⟨k,rfl⟩
  · exact ⟨A,rfl⟩
  rcases split k with rfl|⟨t,rfl⟩
  · exact ⟨B,rfl⟩
  rcases split t with rfl|⟨u,rfl⟩
  · exact ⟨C,rfl⟩
  obtain ⟨l,r,e⟩ := nonzero_key _ (no_zero u)
  have eqn : join l r = next (next (next u)) := congrArg (fun z => next (next z)) e
  rw [← eqn] at ih ⊢
  obtain ⟨a,h⟩ := ih l (left_lt _ _)
  obtain ⟨b,g⟩ := ih r (right_lt _ _)
  exact ⟨joint a b,congrArg₂ join h g⟩

theorem not_leaf (i : Label) (x y : Count) : markName i ≠ join x y := by
  have h : zero <ₙ key x y := (first x).then_lt (key_left y x)
  rcases i with _|(_|_)
  · exact h.keep.keep.ne
  · exact ((first _).then_lt h.keep.keep).ne
  exact ((first _).raise.then_lt h.keep.keep).ne

theorem unambiguous (l r : Word) (h : number l = number r) : l = r := by
  induction l generalizing r with
  | point i =>
    cases r with
    | joint => exact (not_leaf i _ _ h).elim
    | point j =>
      rcases i with _|(_|_) <;> rcases j with _|(_|_) <;> first
        | rfl
        | exact (no_zero _ h).elim
        | exact (no_zero _ h.symm).elim
        | exact (no_zero _ (cancel h)).elim
        | exact (no_zero _ (cancel h.symm)).elim
  | joint x y a b =>
    cases r with
    | point i => exact (not_leaf i _ _ h.symm).elim
    | joint u v =>
      have g := key_unique (number x) (number y) (number u) (number v) (cancel (cancel h))
      exact congrArg₂ joint (a _ g.1) (b _ g.2)

end ReasonProblem.Prediction
