import Knowing.RecurringPatterns

/-! # Every compatible system of finite supports describes exactly one closed set -/

noncomputable section
namespace Knowing.MarkedOracle
open Finset
open scoped Classical

namespace Cells

theorem shorter {m r : ℕ} (le : m ≤ r) {x y : Point} (eq : cut r x = cut r y) :
    cut m x = cut m y := by
  rw [←cut_extend le x,eq,cut_extend le]

/-- 'live' says a cell recurs at arbitrarily late times. This formulation
only needs the standard finite cell diagrams, even for a nonstandard model. -/
structure Tree (live : Word → Prop) : Prop where
  root : ∃ x : Point, live ⟨0,cut 0 x⟩
  parent : ∀ (m r : ℕ), m ≤ r → ∀ x : Point, live ⟨r,cut r x⟩ → live ⟨m,cut m x⟩
  child : ∀ k (x : Point), live ⟨k,cut k x⟩ →
    ∃ y : Point, cut k x = cut k y ∧ live ⟨k+1,cut (k+1) y⟩

def limit (live : Word → Prop) (x : Point) := ∀ k, live ⟨k,cut k x⟩
def closed (F : Point → Prop) := ∀ x, (∀ k, ∃ y, F y ∧ cut k x = cut k y) → F x

variable {live : Word → Prop} {F : Point → Prop} {m : ℕ}

theorem limit_closed (L : Word → Prop) : closed (limit L) := by
  intro x h k
  obtain ⟨y,hy,e⟩ := h k
  rw [e]
  exact hy k

theorem through (tree : Tree live) (x : Point) (start : live ⟨m,cut m x⟩) :
    ∃ y, limit live y ∧ cut m x = cut m y := by
  have select (k : ℕ) (z : Point) : ∃ y, live ⟨k,cut k z⟩ →
      cut k z = cut k y ∧ live ⟨k+1,cut (k+1) y⟩ := by
    by_cases h : live ⟨k,cut k z⟩
    · obtain ⟨y,ok⟩ := tree.child k z h
      exact ⟨y,fun _ => ok⟩
    exact ⟨z,fun good => (h good).elim⟩
  choose nextPt take using select
  let g : ℕ → Point := Nat.rec x fun i z => nextPt (m+i) z
  have ok (k : ℕ) : live ⟨m+k,cut (m+k) (g k)⟩ := by
    induction k with
    | zero => exact start
    | succ k ih => exact (take _ _ ih).2
  have ext (i j : ℕ) (le : i ≤ j) : cut (m+i) (g i) = cut (m+i) (g j) := by
    induction j, le using Nat.le_induction with
    | base => rfl
    | succ j hj ih => exact ih.trans (shorter (by omega) (take _ _ (ok j)).1)
  let y : Point := fun i => g (i+1) i
  have agrees (k : ℕ) : cut (m+k) (g k) = cut (m+k) y := by
    funext i
    let j := k+i.val+1
    have e := ext k j (by unfold j; omega)
    have f := ext (i.val+1) j (by unfold j; omega)
    exact (congrFun e i).trans (congrFun f ⟨i.val,by omega⟩).symm
  refine ⟨y,fun k => tree.parent k (m+k) (Nat.le_add_left _ _) y ?_,agrees 0⟩
  rw [←agrees k]
  exact ok k

theorem represented (tree : Tree live) (u : Block m) :
    live ⟨m,u⟩ ↔ ∃ x, limit live x ∧ cut m x = u := by
  constructor
  · intro h
    obtain ⟨x,hx,e⟩ := through tree (extend u) (m:=m) (by rw [cut_self]; exact h)
    exact ⟨x,hx,e.symm.trans (cut_self u)⟩
  rintro ⟨x,hx,rfl⟩
  exact hx m

theorem nonempty_limit (tree : Tree live) : ∃ x, limit live x := by
  obtain ⟨z,hz⟩ := tree.root
  obtain ⟨x,hx,_⟩ := through tree z hz
  exact ⟨x,hx⟩

theorem unique (cl : closed F)
    (agrees : ∀ k (u : Block k), live ⟨k,u⟩ ↔ ∃ y, F y ∧ cut k y = u) :
    F = limit live := by
  funext x
  apply propext
  constructor
  · exact fun hx k => (agrees k _).mpr ⟨x,hx,rfl⟩
  intro h
  apply cl x
  intro k
  obtain ⟨y,hy,e⟩ := (agrees k _).mp (h k)
  exact ⟨y,hy,e.symm⟩

end Cells

end Knowing.MarkedOracle
