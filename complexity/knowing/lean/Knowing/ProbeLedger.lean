import Knowing.SparseTail

/-! # Cumulative probe choices and weights charged before discovery -/

noncomputable section
namespace Knowing.SparseQueries
open Finset
open scoped Classical

variable {R C : Type} [Fintype R] [Fintype C] [DecidableEq C]

/-- Weights in units of the cap. The total is updated even on
addresses already read. The paid cells are a monotone function of it. -/
abbrev Weights (R C : Type) := ℕ → R → C → ℝ

def total (a : Weights R C) (t : ℕ) (i : R) (j : C) := ∑ s ∈ range t, a s i j

def primary (a : Weights R C) (t : ℕ) (i : R) :=
  univ.filter fun j => 1 < total a t i j

def seen (a : Weights R C) (t : ℕ) (i : R) :=
  if Fintype.card C ≤ 2*(primary a t i).card then univ else primary a t i

def chargeAt (a : Weights R C) (s : ℕ) (i : R) (j : Option C) :=
  match j with
  | none => 0
  | some c => if c ∈ seen a (s+1) i then 0 else a s i c

def book (a : Weights R C) (t : ℕ) (i : R) (j : Option C) :=
  ∑ s ∈ range t, chargeAt a s i j

variable {a : Weights R C} {m n : ℕ}

omit [Fintype R] [Fintype C] [DecidableEq C] in
theorem total_nonneg (pos : ∀ s < n, ∀ i j, 0 ≤ a s i j) (i : R) (j : C) :
    0 ≤ total a n i j := sum_nonneg fun s hs => pos s (mem_range.mp hs) i j

omit [Fintype R] in
theorem seen_mono (pos : ∀ s < n, ∀ i j, 0 ≤ a s i j) (le : m ≤ n) (i : R) :
    seen a m i ⊆ seen a n i := by
  have sub : primary a m i ⊆ primary a n i := by
    intro j h
    refine mem_filter.mpr ⟨mem_univ _, (mem_filter.mp h).2.trans_le ?_⟩
    exact sum_le_sum_of_subset_of_nonneg (range_mono le) fun s hs _ => pos s (mem_range.mp hs) i j
  have cards := card_le_card sub
  unfold seen
  split_ifs <;> first | exact subset_univ _ | exact sub | omega

omit [Fintype R] in
theorem charge_range {s : ℕ} (pos : ∀ i j, 0 ≤ a s i j) (i : R) (j : Option C) :
    0 ≤ chargeAt a s i j ∧ chargeAt a s i j ≤ Option.elim j 0 (a s i) := by
  cases j with
  | none => simp [chargeAt]
  | some j =>
    simp only [chargeAt,Option.elim]
    split <;> simp [pos]

omit [Fintype R] in
theorem book_bound (pos : ∀ s < n, ∀ i j, 0 ≤ a s i j) (i : R) (j : Option C) :
    book a n i j ≤ 1 := by
  cases j with
  | none => simp [book,chargeAt]
  | some j =>
    induction n with
    | zero => simp [book]
    | succ n ih =>
      by_cases read : j ∈ seen a (n+1) i
      · rw [book,sum_range_succ,show chargeAt a n i (some j) = 0 by simp [chargeAt,read],add_zero]
        exact ih fun s h => pos s (Nat.lt_succ_of_lt h)
      have light : total a (n+1) i j ≤ 1 := by
        by_contra! ex
        apply read
        unfold seen
        split
        · exact mem_univ _
        exact mem_filter.mpr ⟨mem_univ _,ex⟩
      refine le_trans ?_ light
      exact sum_le_sum fun s h => (charge_range (pos s (mem_range.mp h)) i (some j)).2

omit [Fintype R] [DecidableEq C] in
theorem row_price (pos : ∀ s < n, ∀ i j, 0 ≤ a s i j) (i : R) :
    ((seen a n i).card:ℝ) ≤ 2 * ∑ j, total a n i j := by
  have raw : ((primary a n i).card:ℝ) ≤ ∑ j, total a n i j := by
    calc
      _ = ∑ _j ∈ primary a n i, (1:ℝ) := by simp
      _ ≤ ∑ j ∈ primary a n i, total a n i j :=
        sum_le_sum fun j h => (mem_filter.mp h).2.le
      _ ≤ _ := sum_le_sum_of_subset_of_nonneg (subset_univ _)
        fun j _ _ => total_nonneg pos i j
  have double : (seen a n i).card ≤ 2 * (primary a n i).card := by
    unfold seen
    split
    · rwa [card_univ]
    omega
  exact (Nat.cast_le.mpr double : ((seen a n i).card:ℝ) ≤ _).trans (by
    rw [Nat.cast_mul,Nat.cast_ofNat]
    exact mul_le_mul_of_nonneg_left raw (by norm_num))

omit [DecidableEq C] in
theorem probe_price {D : ℝ} (pos : ∀ s < n, ∀ i j, 0 ≤ a s i j)
    (budget : (∑ s ∈ range n, ∑ i, ∑ j, a s i j) ≤ D) :
    (∑ i, ((seen a n i).card:ℝ)) ≤ 2*D := by
  refine (sum_le_sum (s:=univ) fun i _ => row_price pos i).trans ?_
  rw [← mul_sum]
  refine mul_le_mul_of_nonneg_left (le_trans (le_of_eq ?_) budget) (by norm_num)
  unfold total
  conv_rhs => rw [sum_comm]
  exact sum_congr rfl fun _ _ => sum_comm

end Knowing.SparseQueries
