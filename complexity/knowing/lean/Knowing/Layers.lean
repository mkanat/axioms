import Knowing.Weight
import Mathlib.Data.Fintype.Pi
import Mathlib.Tactic.Linarith
import Mathlib.Tactic.Positivity

/-!
# Counting transcripts when later cells can see all earlier cells

A world consists of hidden data and one independent choice at each cell.
An answer can depend on every strictly lower level as well as on the
hidden data. We need only that given those, the answer identifies the
cell's own choice. A program can read the cells in any order.
-/

noncomputable section
namespace Knowing.Layers
open Finset
open scoped Classical

abbrev World (H : Type) {I : Type} (S : I → Type) := H × (∀ i, S i)

structure Table (H I X : Type) (S : I → Type) where
  level : I → ℕ
  value : World H S → I → X
  decode : ∀ w z i, w.1 = z.1 →
    (∀ j, level j < level i → w.2 j = z.2 j) → value w i = value z i → w.2 i = z.2 i

variable {H I X G : Type} {S : I → Type} [∀ i, Fintype (S i)]

def capacity (v : Finset I) (S : I → Type) [∀ i, Fintype (S i)] :=
  ∏ i ∈ v, (Fintype.card (S i) : ℝ)

theorem capacity_nonneg (v : Finset I) : 0 ≤ capacity v S :=
  prod_nonneg (fun _ _ => Nat.cast_nonneg _)

theorem remove {v : Finset I} {i : I} (h : i ∈ v) :
    (Fintype.card (S i) : ℝ) * capacity (v.erase i) S = capacity v S :=
  mul_prod_erase _ (fun j => (Fintype.card (S j) : ℝ)) h

variable (T : Table H I X S)

def Known (v : Finset I) (pool : Finset (World H S)) :=
  ∀ w ∈ pool, ∀ z ∈ pool, ∀ i ∉ v, T.value w i = T.value z i

variable {T} {v : Finset I} {pool : Finset (World H S)}

omit [∀ i, Fintype (S i)] in
theorem Known.seen (k : Known T v pool) (i : I) (x : X) :
    Known T (v.erase i) (pool.filter (fun w => T.value w i = x)) := by
  intro w hw z hz j hj
  obtain ⟨a,b⟩ := mem_filter.mp hw
  obtain ⟨c,d⟩ := mem_filter.mp hz
  by_cases same : j = i
  · subst j
    exact b.trans d.symm
  exact k _ a _ c j (fun mem => hj (mem_erase.mpr ⟨same,mem⟩))

omit [∀ i, Fintype (S i)] in
theorem Known.unique (k : Known T v pool) {w z : World H S} (hw : w ∈ pool) (hz : z ∈ pool)
    (h : w.1 = z.1) (agree : ∀ i ∈ v, w.2 i = z.2 i) : w = z := by
  have all (n : ℕ) : ∀ i, T.level i < n → w.2 i = z.2 i := by
    induction n with
    | zero => exact fun _ bad => False.elim (Nat.not_lt_zero _ bad)
    | succ n ih =>
      intro i small
      by_cases mem : i ∈ v
      · exact agree i mem
      exact T.decode w z i h (fun j less => ih j (by omega)) (k w hw z hz i mem)
  exact Prod.ext h (funext fun i => all (T.level i+1) i (Nat.lt_succ_self _))

theorem Known.leaf (k : Known T v pool) (u : Finset H) :
    ((pool.filter (fun w => w.1 ∈ u)).card : ℝ) ≤ u.card * capacity v S := by
  let c := pool.filter (fun w => w.1 ∈ u)
  let f : c → ↥u × (∀ j : ↥v, S j.val) :=
    fun w => (⟨w.val.1,(mem_filter.mp w.property).2⟩,fun j => w.val.2 j.val)
  have inj : Function.Injective f := by
    intro a b eq
    refine Subtype.ext (k.unique (mem_filter.mp a.property).1 (mem_filter.mp b.property).1
      (congrArg (fun t => t.1.val) eq) (fun i hi => ?_))
    exact congrArg (fun t => t.2 ⟨i,hi⟩) eq
  have le := Fintype.card_le_of_injective f inj
  rw [Fintype.card_coe,Fintype.card_prod,Fintype.card_coe,Fintype.card_pi] at le
  have h := (Nat.cast_le (α:=ℝ)).mpr le
  rw [Nat.cast_mul,Nat.cast_prod,prod_coe_sort_eq_attach] at h
  rw [capacity,← prod_attach v]
  exact h

end Knowing.Layers
