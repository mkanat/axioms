import Mathlib.Data.Nat.Basic
import Mathlib.Order.Monotone.Basic
import Mathlib.Tactic.ByContra

/-! # One visible step for each completed search -/

noncomputable section
namespace Knowing.Provability
open scoped Classical

/-- At stage `n` ask for the earliest unfinished task. The evidence for
task `k` available at that stage is `r k n`. Advance at most once. -/
def completed (r : ℕ → ℕ → Prop) : ℕ → ℕ
  | 0 => 0
  | n+1 =>
    let k := completed r n
    if r k n then k+1 else k

def event (r : ℕ → ℕ → Prop) (n : ℕ) : Prop := r (completed r n) n

def often (a : ℕ → Prop) : Prop := ∀ lo, ∃ n, lo ≤ n ∧ a n

variable {r : ℕ → ℕ → Prop}

theorem tick (n : ℕ) (hit : event r n) : completed r (n+1) = completed r n + 1 := by
  unfold event at hit
  simp [completed,hit]

theorem stay (n : ℕ) (miss : ¬event r n) : completed r (n+1) = completed r n := by
  unfold event at miss
  simp [completed,miss]

theorem grows (r : ℕ → ℕ → Prop) : Monotone (completed r) := by
  apply monotone_nat_of_le_succ
  intro n
  by_cases h : event r n
  · rw [tick n h]
    omega
  · rw [stay n h]

theorem found (n : ℕ) : ∀ k < completed r n, ∃ t, t < n ∧ r k t := by
  induction n with
  | zero => simp [completed]
  | succ n ih =>
    intro k hk
    by_cases lt : k < completed r n
    · obtain ⟨t,ht,w⟩ := ih k lt
      exact ⟨t, by omega, w⟩
    by_cases h : event r n
    · rw [tick n h] at hk
      have eq : k = completed r n := by omega
      exact ⟨n, Nat.lt_succ_self n, by rw [eq]; exact h⟩
    · exact False.elim (lt (by rw [stay n h] at hk; exact hk))

theorem seen (inf : often (event r)) (k : ℕ) : ∃ n, k ≤ completed r n := by
  induction k with
  | zero => exact ⟨0, Nat.zero_le _⟩
  | succ k ih =>
    obtain ⟨n,hn⟩ := ih
    obtain ⟨t,nt,hit⟩ := inf n
    exact ⟨t+1, by rw [tick t hit]; exact Nat.succ_le_succ (hn.trans (grows r nt))⟩

theorem repeated_iff (persistent : ∀ k n t, n ≤ t → r k n → r k t) :
    often (event r) ↔ ∀ k, ∃ n, r k n := by
  constructor
  · intro inf k
    obtain ⟨n,hn⟩ := seen inf (k+1)
    obtain ⟨t,_,hit⟩ := found n k hn
    exact ⟨t,hit⟩
  intro all lo
  obtain ⟨s,hs⟩ := all (completed r lo)
  by_contra! h
  have freeze (d : ℕ) : completed r (lo+d) = completed r lo := by
    induction d with
    | zero => rfl
    | succ d ih => exact (stay (lo+d) (h _ (by omega))).trans ih
  apply h (lo+s) (by omega)
  unfold event
  rw [freeze]
  exact persistent _ s _ (by omega) hs

end Knowing.Provability
