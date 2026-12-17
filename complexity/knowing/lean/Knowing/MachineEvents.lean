import Knowing.VisibleEvents
import Mathlib.Computability.PartrecCode

/-! # A bounded run exposes an unbounded totality statement -/

noncomputable section
namespace Knowing.Provability
open Finset
open scoped Classical

open Nat.Partrec

/-- The bounded evaluator in mathlib. Its bound is on the approximation
stage. No time bound for computing `evaln` is used here. -/
def halted (c : Code) (x t : ℕ) : Prop :=
  ∃ y, y ∈ Code.evaln t c x

theorem halted_mono (c : Code) (x t u : ℕ) (tu : t ≤ u) (h : halted c x t) :
    halted c x u := by
  obtain ⟨v,hv⟩ := h
  exact ⟨v,Code.evaln_mono tu hv⟩

theorem halts_everywhere (c : Code) :
    often (event (halted c)) ↔ ∀ x, ∃ y, y ∈ Code.eval c x := by
  rw [repeated_iff (halted_mono c)]
  constructor
  · intro h x
    obtain ⟨_,y,hy⟩ := h x
    exact ⟨y,Code.evaln_sound hy⟩
  · intro h x
    obtain ⟨y,hy⟩ := h x
    obtain ⟨t,ht⟩ := Code.evaln_complete.mp hy
    exact ⟨t,y,ht⟩

/-- A code in a list with a guarantee of totality. The list may use
the constant zero program for all indices lacking a proof. -/
structure Verified where
  machine : ℕ → Code
  halts : ∀ i x, ∃ y, y ∈ Code.eval (machine i) x

/-- Wait for the first `k+1` programs on input `k` and wait past all their
outputs. The stage is observable by a finite computation. -/
def Verified.ready (L : Verified) (k t : ℕ) : Prop :=
  ∀ i ≤ k, ∃ y < t, y ∈ Code.evaln t (L.machine i) k

theorem Verified.later (L : Verified) (k t u : ℕ) (tu : t ≤ u) (h : L.ready k t) :
    L.ready k u := by
  intro i hi
  obtain ⟨y,lt,hy⟩ := h i hi
  exact ⟨y, Nat.lt_of_lt_of_le lt tu, Code.evaln_mono tu hy⟩

theorem Verified.finished (L : Verified) (k : ℕ) : ∃ t, L.ready k t := by
  have enough (m : ℕ) : ∃ t, ∀ i < m, ∃ y < t, y ∈ Code.evaln t (L.machine i) k := by
    induction m with
    | zero => exact ⟨0,by simp⟩
    | succ m ih =>
      obtain ⟨t,ht⟩ := ih
      obtain ⟨y,hy⟩ := L.halts m k
      obtain ⟨s,hs⟩ := Code.evaln_complete.mp hy
      refine ⟨s+t+y+1, ?_⟩
      intro i hi
      by_cases eq : i = m
      · subst i
        exact ⟨y, by omega, Code.evaln_mono (by omega : s ≤ _) hs⟩
      obtain ⟨z,lt,hz⟩ := ht i (by omega)
      exact ⟨z, by omega, Code.evaln_mono (by omega : t ≤ _) hz⟩
  obtain ⟨t,ht⟩ := enough (k+1)
  exact ⟨t,fun i hi => ht i (by omega)⟩

theorem Verified.frequent (L : Verified) : often (event L.ready) :=
  (repeated_iff L.later).mpr L.finished

/-- At every index from `i` on, the output of machine `i` is too small. -/
theorem Verified.late (L : Verified) {i k y : ℕ} (ik : i ≤ k)
    (out : y ∈ Code.eval (L.machine i) k) : ¬L.ready k y := by
  intro h
  obtain ⟨z,lt,hz⟩ := h i ik
  have eq : z = y := Part.mem_unique (Code.evaln_sound hz) out
  omega

end Knowing.Provability
