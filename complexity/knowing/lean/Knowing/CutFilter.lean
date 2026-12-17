import Knowing.CutCharge

/-! # Filtering a list of possible cuts without access to the table -/

noncomputable section
namespace Knowing.Comparison
open Finset
open scoped Classical

variable {A I : Type} [LinearOrder I] {S : Finset I} {u : I → Bool}
  {l k n : ℕ} {K Y : Finset A} {P : I → Program A}

def mistakes (u : I → Bool) (S : Finset I) (i : I) :=
  S.filter fun j => ¬(u j = true ↔ j ≤ i)

def near (u : I → Bool) (S : Finset I) (l : ℕ) :=
  S.filter fun i => (mistakes u S i).card ≤ l

theorem near_size (u : I → Bool) (S : Finset I) (l : ℕ) :
    (near u S l).card ≤ 2*l+1 := by
  let W := near u S l
  by_cases h : W.Nonempty
  swap
  · show W.card ≤ _
    simp [not_nonempty_iff_eq_empty.mp h]
  let x := W.min' h
  let y := W.max' h
  have low : x ∈ near u S l := min'_mem _ _
  have high : y ∈ near u S l := max'_mem _ _
  let E := mistakes u S
  have sub : W ⊆ insert x (E x ∪ E y) := by
    intro z hz
    by_cases e : z = x
    · exact mem_insert.mpr (.inl e)
    have mem : z ∈ S := (mem_filter.mp (show z ∈ near u S l from hz)).1
    have lo : ¬z ≤ x := fun le => e (le_antisymm le (min'_le W z hz))
    have hi : z ≤ y := le_max' W z hz
    refine mem_insert.mpr (.inr ?_)
    by_cases yes : u z = true
    · exact mem_union_left _ (mem_filter.mpr ⟨mem,fun h => lo (h.mp yes)⟩)
    exact mem_union_right _ (mem_filter.mpr ⟨mem,fun h => yes (h.mpr hi)⟩)
  rw [two_mul]
  apply (card_le_card sub).trans
  exact (card_insert_le ..).trans (Nat.add_le_add_right
    ((card_union_le ..).trans (Nat.add_le_add (mem_filter.mp low).2 (mem_filter.mp high).2)) _)

def uses (P : I → Program A) (K Y : Finset A) (i : I) := (P i).path Y \ K

def group (P : I → Program A) (S : Finset I) (K Y : Finset A) (a : A) :=
  S.filter fun i => a ∈ uses P K Y i

def cap (k n : ℕ) := (4*k+1)^n

/-- Survive both stages. At every used address the cut must pass for
*some* reply. Then it must be close to the simulated sequence. -/
def sieve (P : I → Program A) (k : ℕ) : ℕ → Finset I → Finset A → Finset A → Finset I
  | 0, S, _, Y => near (fun j => (P j).out Y) S 0
  | n+1, S, K, Y =>
    let branch := fun a b => sieve P k n (group P S K Y a) (insert a K) (Program.put a b Y)
    let kept := S.filter fun i => ∀ a ∈ uses P K Y i, ∃ b, i ∈ branch a b
    near (fun j => (P j).out Y) kept (k * (2*cap k n))

theorem sieve_bound (P : I → Program A) (k n : ℕ) (S : Finset I) (K Y : Finset A) :
    (sieve P k n S K Y).card ≤ cap k n := by
  cases n with
  | zero => exact near_size _ _ _
  | succ n =>
    rw [sieve]
    apply (near_size ..).trans
    have one : 1 ≤ (4*k+1)^n := Nat.one_le_pow _ _ (by omega)
    unfold cap
    rw [pow_succ']
    nlinarith

theorem sieve_subset (P : I → Program A) (k n : ℕ) (S : Finset I) (K Y : Finset A) :
    sieve P k n S K Y ⊆ S := by
  cases n with
  | zero => exact filter_subset ..
  | succ n =>
    rw [sieve]
    exact (filter_subset ..).trans (filter_subset ..)

end Knowing.Comparison
