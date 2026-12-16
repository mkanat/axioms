import Knowing.ThinSets
import Knowing.OracleClasses
import Mathlib.Data.List.OfFn

/-! # Representing a path through adaptive membership questions -/

noncomputable section
namespace Knowing.Probes
open Blocks Fast Finset
open scoped Classical

open Patterns

abbrev Addresses := Finset Word
abbrev Sheet := Finset ℕ

def flags (q : ℕ) (y : Sheet) := List.ofFn fun j : Fin q => decide (j.val ∈ y)

def address (ask : Processor) (x : Word) (y : Sheet) (j : ℕ) := ask x (flags j y)

def marked (q : ℕ) (A : Addresses) (ask : Processor) (x : Word) (y : Sheet) :=
  (range q).filter fun j => address ask x y j ∈ A

def lookup (A : Addresses) (w : Word) : Bool := decide (w ∈ A)

variable {q k : ℕ} {y : Sheet} {A : Addresses} {ask : Processor} {x : Word}

theorem flags_succ (q : ℕ) (y : Sheet) :
    flags (q+1) y = flags q y ++ [decide (q ∈ y)] := by
  unfold flags
  rw [List.ofFn_succ',List.concat_eq_append]
  rfl

theorem follows (q : ℕ) (A : Addresses) (ask : Processor) (x : Word) (y : Sheet) :
    flags q y = transcript (lookup A) ask x q ↔
      ∀ j < q, j ∈ y ↔ address ask x y j ∈ A := by
  induction q with
  | zero => simp [flags,transcript]
  | succ q ih =>
    have step : transcript (lookup A) ask x (q+1) =
        transcript (lookup A) ask x q ++ [lookup A (ask x (transcript (lookup A) ask x q))] := by
      rw [transcript,Function.iterate_succ_apply']
      rfl
    rw [step,flags_succ,List.append_singleton_inj]
    constructor
    · rintro ⟨eq,b⟩ j hj
      rcases Nat.lt_or_eq_of_le (Nat.le_of_lt_succ hj) with lt|rfl
      · exact ih.mp eq _ lt
      · simpa [lookup,address,eq] using b
    · intro h
      have eq := ih.mpr (fun j hj => h j (by omega))
      exact ⟨eq,by rw [← eq]; simp [lookup,h q (by omega),address]⟩

theorem only_path (sub : y ⊆ range q) :
    y = marked q A ask x y ↔ flags q y = transcript (lookup A) ask x q := by
  rw [follows]
  constructor
  · intro e j hj
    exact (Finset.ext_iff.mp e j).trans (by simp [marked,hj])
  · intro h
    ext i
    by_cases hi : i < q
    · simp [marked,hi,h i hi]
    · have out : i ∉ y := fun hy => hi (mem_range.mp (sub hy))
      simp [marked,hi,out]

def printed (w : Word) := (range w.length).filter fun i => w.getD i false = true

theorem print_flags (sub : y ⊆ range q) : printed (flags q y) = y := by
  ext i
  by_cases hi : i < q
  · simp [printed,flags,List.getD_eq_getElem?_getD,hi]
  · have out : i ∉ y := fun hy => hi (mem_range.mp (sub hy))
    simp [printed,flags,hi,out]

theorem flags_print (w : Word) : flags w.length (printed w) = w := by
  apply List.ext_getElem
  · simp [flags]
  intro i _ hi
  simp [flags,printed,List.getD_eq_getElem?_getD]

theorem consistent (light : ∀ y, y ⊆ marked q A ask x y → (marked q A ask x y).card ≤ k) :
    let w := transcript (lookup A) ask x q
    printed w ∈ small (range q) k ∧
      ∀ y ∈ small (range q) k, y = marked q A ask x y ↔ y = printed w := by
  let w := transcript (lookup A) ask x q
  have len : w.length = q := length_transcript ..
  have sub : printed w ⊆ range q := by rw [← len]; exact filter_subset ..
  have path : flags q (printed w) = w := by rw [← len,flags_print]
  have yes : printed w = marked q A ask x (printed w) := (only_path sub).mpr path
  refine ⟨mem_small.mpr ⟨sub,by rw [yes]; exact light _ (le_of_eq yes)⟩,?_⟩
  intro y hy
  constructor
  · intro eq
    have a := (mem_small.mp hy).1
    rw [← print_flags a,(only_path a).mp eq]
  · rintro rfl
    exact yes

theorem marked_bound (sparse : A.card ≤ k) (different : Set.InjOn (address ask x y) ↑(range q)) :
    (marked q A ask x y).card ≤ k :=
  (card_le_card_of_injOn (address ask x y) (fun _ h => (mem_filter.mp h).2)
    (different.mono (filter_subset _ _))).trans sparse

end Knowing.Probes
