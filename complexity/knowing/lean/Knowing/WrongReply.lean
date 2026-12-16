import Knowing.HashImage
import Knowing.Prune

/-!
# Listing a unique output using only incorrect vectors

A query assigns one column to each output position. The reply
is a single group element. When there is a unique projected
output, its label must differ from that reply on every query.
No condition is placed on the replies for the size bound.
-/

noncomputable section
namespace Knowing.Hash
open Finset
open scoped Classical

variable {I G : Type} [AddCommGroup G]

abbrev Reply (I G : Type) := (I → G) → G

def Wrong (R : Reply I G) (a : Finset I) : Prop := ∀ c, R c ≠ value c a

def limit [DecidableEq I] (t : Finset I) (c : I → G) (i : I) := if i ∈ t then c i else 0

theorem read_prefix [DecidableEq I] (t a : Finset I) (c : I → G) :
    value (limit t c) a = value c (a ∩ t) := by
  unfold value limit
  rw [← sum_filter,filter_mem_eq_inter]

/-- Each coordinate of the label is the parity of a specified mask. -/
theorem queries {r : ℕ} (c : I → Batch.Masks r) (a : Finset I) (j : Fin r) :
    value c a j = Batch.parity a (fun i => c i j) := by
  simp [value,Batch.parity]

variable [Fintype G] [Fintype I] [Fast.Code G] [Fast.Code I] (R : Reply I G)

def prune (t : Finset I) : ℕ → Finset (Finset I) → Finset (Finset I)
  | 0, C => C
  | fuel+1, C =>
    if Fintype.card G ^ 2 ≤ C.card then
      let c : I → G := single C
      prune t fuel (C.filter (fun b => R (limit t c) ≠ value c b))
    else C

theorem small (t : Finset I) (fuel : ℕ) (C : Finset (Finset I)) (budget : C.card ≤ fuel) :
    (prune R t fuel C).card < Fintype.card G ^ 2 := by
  induction fuel generalizing C with
  | zero =>
    rw [prune]
    have : 0 < Fintype.card G := Fintype.card_pos
    exact budget.trans_lt (by positivity)
  | succ fuel ih =>
    rw [prune]
    split
    next big =>
      let c : I → G := single C
      let z := R (limit t c)
      have hz : z ∈ C.image (value c) := by rw [full _ big]; exact mem_univ _
      obtain ⟨b,hb,e⟩ := mem_image.mp hz
      have down : (C.filter (fun b => z ≠ value c b)).card < C.card := by
        apply card_lt_card
        exact ⟨filter_subset _ _,fun h => (mem_filter.mp (h hb)).2 e.symm⟩
      exact ih _ (Nat.le_of_lt_succ (down.trans_le budget))
    next h => exact Nat.lt_of_not_ge h

theorem keep {a : Finset I} (ok : Wrong R a) (t : Finset I) (fuel : ℕ)
    {C : Finset (Finset I)} (h : a ∩ t ∈ C) : a ∩ t ∈ prune R t fuel C := by
  induction fuel generalizing C with
  | zero => exact h
  | succ fuel ih =>
    rw [prune]
    split
    · refine ih (mem_filter.mpr ⟨h,?_⟩)
      rw [← read_prefix]
      apply ok
    exact h

def extend : List I → Finset (Finset I)
  | [] => {∅}
  | i::l =>
    let C := Batch.children i (extend l)
    prune R (insert i l.toFinset) C.card C

theorem width (l : List I) :
    (extend R l).card ≤ Fintype.card G ^ 2 := by
  cases l with
  | nil =>
    simp only [extend,card_singleton]
    exact Nat.succ_le_of_lt (by have := Fintype.card_pos (α:=G); positivity)
  | cons i l => exact (small R _ _ _ le_rfl).le

theorem correct {a : Finset I} (ok : Wrong R a) (l : List I) :
    a ∩ l.toFinset ∈ extend R l := by
  induction l with
  | nil => simp [extend]
  | cons i l ih =>
    rw [extend,List.toFinset_cons]
    apply keep _ ok
    by_cases h : i ∈ a
    · have e : a ∩ insert i l.toFinset = insert i (a ∩ l.toFinset) := by
        ext j
        by_cases v : j = i <;> simp [v,h]
      rw [e]
      exact mem_union.mpr (.inr (mem_image_of_mem _ ih))
    have e : a ∩ insert i l.toFinset = a ∩ l.toFinset := by
      ext j
      by_cases v : j = i <;> simp [v,h]
    rw [e]
    exact mem_union.mpr (.inl ih)

def outputs := extend R (Fast.ordered univ)

theorem shortlist :
    (outputs R).card ≤ Fintype.card G ^ 2 ∧
      ∀ a, Wrong R a → a ∈ outputs R := by
  refine ⟨width R _,fun a h => ?_⟩
  have e : (Fast.ordered (univ : Finset I)).toFinset = univ := by ext; simp
  simpa [outputs,e] using correct R h (Fast.ordered univ)

end Knowing.Hash
