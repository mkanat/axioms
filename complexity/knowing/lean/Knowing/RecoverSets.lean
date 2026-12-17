import Knowing.CompressionClasses

/-! # If every collision certificate fails, the output determines the input set -/

noncomputable section
namespace Knowing.Compression
open Finset
open scoped Classical

open Blocks Fast Batch Computability ComplexityTheory

variable {D : Word → Bool} {R : Related} {f : Encoder} {m n k : ℕ}
    {X Y : Type} [Fintype X] {q : Y → Word}

/-- One common family works for all sublists, arities, and orderings.
Only the first sublist is required to have distinct entries. -/
def Recovers (f : Encoder) (u : X → Word) :=
  ∀ (t : ℕ), t ≤ Fintype.card X → ∀ a c : Fin t → X, Function.Injective a →
    f (List.ofFn (u ∘ a)) = f (List.ofFn (u ∘ c)) → ∀ j, ∃ i, c i = a j

def Family (D : Word → Bool) (R : Related) (f : Encoder) (n : ℕ)
    (X : Type) [Fintype X] :=
  ∃ u : X → Word, Function.Injective u ∧ (∀ i, (u i).length ≤ n) ∧
    (∀ i, D (u i) = false) ∧ (∀ i j, R (u i,u j) = true) ∧ Recovers f u

theorem distinct_of_failure (fail : ¬∃ w : Evidence Y m, Pass q R f w)
    (refl : ∀ a, R (a,a) = true) : Function.Injective q := by
  intro i j eq
  by_contra ne
  apply fail
  refine from_arrays (Nat.zero_le m) (fun _ => i) (fun _ => j) 0
    (fun _ => ⟨refl _,by rw [eq]; exact refl _⟩)
    (fun a => ⟨fun h => False.elim (h (by omega)),Ne.symm ne⟩) ?_
  simp [eq]

theorem recover_of_failure (fail : ¬∃ w : Evidence Y m, Pass q R f w)
    {u : X → Y} (inj : Function.Injective u)
    (links : ∀ i j, R (q (u i),q (u j)) = true) (bound : Fintype.card X ≤ m+1) :
    Recovers f (q ∘ u) := by
  intro t le a c uniq eq j
  by_contra! absent
  apply fail
  cases t with
  | zero => exact Fin.elim0 j
  | succ t =>
    exact from_arrays (Nat.le_of_succ_le_succ (le.trans bound)) (u ∘ a) (u ∘ c) j
      (fun _ => ⟨links _ _,links _ _⟩)
      (fun i => ⟨fun h => inj.ne (uniq.ne h),inj.ne (absent i)⟩) eq

theorem family_of_failure [Fintype Y] (cl : Classes R)
    (hit : ∃ T : Finset Word, T.card ≤ k ∧ ∀ a : Word, a.length ≤ n →
      ∃ z ∈ T, R (z,a) = true)
    (capacity : Fintype.card X ≤ m+1)
    (many : k * Fintype.card X < Fintype.card Y)
    (len : ∀ i, (q i).length ≤ n) (no : ∀ i, D (q i) = false)
    (fail : ¬∃ w : Evidence Y m, Pass q R f w) : Family D R f n X := by
  obtain ⟨T,count,all⟩ := hit
  choose key mem inside using fun i => all _ (len i)
  have room : T.card * Fintype.card X < (univ : Finset Y).card := by
    rw [card_univ]
    exact (Nat.mul_le_mul_right _ count).trans_lt many
  obtain ⟨z,_,large⟩ := exists_lt_card_fiber_of_mul_lt_card_of_maps_to
    (f:=key) (fun i _ => mem i) room
  let S := univ.filter (fun i => key i = z)
  have card : Fintype.card X ≤ Fintype.card ↥S := by rw [Fintype.card_coe]; exact large.le
  obtain ⟨e⟩ := Function.Embedding.nonempty_of_card_le card
  let u := fun i => (e i).val
  have same (i) : R (z,q (u i)) = true := by
    have h : key (u i) = z := (mem_filter.mp (e i).property).2
    exact h ▸ inside (u i)
  have inj : Function.Injective u := fun _ _ h => e.injective (Subtype.ext h)
  have links (i j) := cl.link (same i) (same j)
  exact ⟨q ∘ u,(distinct_of_failure fail cl.relation.refl).comp inj,
    fun i => len _,fun i => no _,links,recover_of_failure fail inj links capacity⟩

end Knowing.Compression
