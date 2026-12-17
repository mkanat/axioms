import Knowing.SelectedTables
import Knowing.ActiveSizes

/-! # Exchanging the branch and delaying the tests for short proof search -/

noncomputable section
namespace Knowing.Provability
open Finset
open scoped Classical

def passed (q : ℕ → Prop) (n : ℕ) := ∀ j < n, q j

def branch (q : ℕ → Prop) (b : Bool) (n : ℕ) :=
  if b then ¬passed q n else passed q n

/-- The two formulas keep opposite difficulty settings even at sizes
before the branch has settled. -/
theorem opposite (q : ℕ → Prop) (n : ℕ) : branch q false n ↔ ¬branch q true n := by
  simp [branch]

theorem pair (P : Panel) (q : ℕ → Prop) :
    (P.easy (branch q false) ↔ ¬∀ n, q n) ∧
    (P.easy (branch q true) ↔ ∀ n, q n) := by
  rw [P.criterion,P.criterion]
  by_cases all : ∀ n, q n
  · have someA : often (branch q false) := fun lo => ⟨lo,le_rfl,fun j _ => all j⟩
    have noB : ¬often (branch q true) := by
      intro h
      obtain ⟨n,_,bad⟩ := h 0
      exact bad (fun j _ => all j)
    simp [someA,noB,all]
  have fail := not_forall.mp all
  obtain ⟨k,bad⟩ := fail
  have noA : ¬often (branch q false) := by
    intro h
    obtain ⟨n,lt,ok⟩ := h (k+1)
    exact bad (ok k lt)
  have someB : often (branch q true) :=
    fun lo => ⟨lo+k+1,by omega,fun ok => bad (ok k (by omega))⟩
  simp [noA,someB,all]

open Nat.Partrec

/-- A stream can have arbitrarily long gaps. Opening test i when the
(i+1)-st event arrives makes the selected lengths detect totality. -/
theorem delayed (S : Schedule) (c : Code)
    (start : ∀ i n, S.start i n ↔ i < completed (halted c) n)
    (bad : S.lateErrors) (patch : ∀ t, ∃ i, ∀ m < t, ¬S.fails i m) :
    S.solves ↔ ¬∀ x, ∃ y, y ∈ Code.eval c x := by
  have order : ∀ i j n, i ≤ j → S.start j n → S.start i n :=
    fun i j n ij sj => (start i n).mpr (lt_of_le_of_lt ij ((start j n).mp sj))
  rw [S.selected bad patch order,← halts_everywhere]
  apply not_congr
  constructor
  · intro all
    rw [repeated_iff (halted_mono c)]
    intro i
    obtain ⟨n,h⟩ := all i
    obtain ⟨t,_,ht⟩ := found n i ((start i n).mp h)
    exact ⟨t,ht⟩
  intro hits i
  obtain ⟨t,ht⟩ := seen hits (i+1)
  exact ⟨t,(start i t).mpr ht⟩

end Knowing.Provability
