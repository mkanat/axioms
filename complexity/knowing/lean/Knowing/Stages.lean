import Knowing.Transcript
import Mathlib.Algebra.Order.BigOperators.Group.Finset
import Mathlib.Algebra.BigOperators.Ring.Finset
import Mathlib.Data.Fintype.BigOperators
import Mathlib.Data.Finset.Range
import Mathlib.Tactic.Linarith

/-! # Adding up small probability gaps across a sequence of projections

All probabilities are finite counts, with a common denominator. The largest
permitted difference in acceptance probabilities is 1/K in one direction.
-/

noncomputable section
namespace Knowing.Inversions
open Finset Matching
open scoped Classical

variable {V W Ω : Type} [Fintype Ω]

def count (f : Signal (Graph V)) (x : Ω → Graph V) := ∑ ω, bit (f (x ω))
def mass (h : Graph V → ℕ) (x : Ω → Graph V) := ∑ ω, h (x ω)

def Gap (s K : ℕ) (x y : Ω → Graph V) :=
  ∀ t ≤ s, ∀ f, Computes (inputs V) t f →
    K * count f x ≤ K * count f y + Fintype.card Ω

theorem Gap.project {x y : Ω → Graph V} {s K : ℕ} (h : Gap s K x y)
    {r : Graph V → Graph W} (hr : Projection r) :
    Gap s K (r ∘ x) (r ∘ y) :=
  fun t lt _ run => h t lt _ (run.restrict _ hr)

variable {s b K L : ℕ} {x y : Ω → Graph V} {h : Graph V → ℕ}

private theorem tally (n k : ℕ) (le : k ≤ n) :
    ∑ i ∈ range n, bit (i < k) = k := by
  have aux (i : ℕ) : bit (i < k) = if i < k then 1 else 0 := by
    by_cases h : i < k <;> simp [bit,h]
  simp_rw [aux]
  have eq : (range n).filter (fun i => i < k) = range k := by ext i; simp; omega
  rw [sum_boole (fun i => i < k)]
  simp [eq]

private theorem sum_thresholds (h : Graph V → ℕ) (small : ∀ g, h g < 2^b)
    (x : Ω → Graph V) :
    ∑ i ∈ range (2^b), count (fun g => i < h g + bit (perfect g)) x =
      mass h x + count perfect x := by
  unfold count mass
  rw [sum_comm,← sum_add_distrib]
  apply sum_congr rfl
  intro ω _
  exact tally _ _ (by have := bit_le (perfect (x ω)); have := small (x ω); omega)

theorem gain (below : ∀ g, h g < 2^b) (th : Thresholds s b perfect h)
    (yes : ∀ ω, perfect (x ω)) (no : ∀ ω, ¬perfect (y ω))
    (gap : Gap ((b+1)*(s+1)) K x y) :
    K * (mass h x + Fintype.card Ω) ≤ K * mass h y + 2^b * Fintype.card Ω := by
  let f := fun i (g : Graph V) => i < h g + bit (perfect g)
  have sep (i) (hi : i ∈ range (2^b)) :
      K * count (f i) x ≤ K * count (f i) y + Fintype.card Ω := by
    obtain ⟨t,cost,run⟩ := th i (mem_range.mp hi)
    exact gap t cost _ run
  have total := sum_le_sum sep
  unfold f at total
  rw [sum_add_distrib,← mul_sum,← mul_sum,sum_thresholds h below,
    sum_thresholds h below] at total
  have hit : count perfect x = Fintype.card Ω := by simp [count,bit,yes]
  have miss : count perfect y = 0 := by simp [count,bit,no]
  simpa [hit,miss] using total

structure Stages (V Ω : Type) (L : ℕ) where
  before : ℕ → Ω → Graph V
  after : ℕ → Ω → Graph V
  yes : ∀ i < L, ∀ ω, perfect (before i ω)
  no : ∀ i < L, ∀ ω, ¬perfect (after i ω)
  grow : ∀ i < L, ∀ ω r c, after i ω r c → before (i+1) ω r c

theorem accumulate (C : Stages V Ω L)
    (inc : Increasing h) (below : ∀ g, h g < 2^b) (th : Thresholds s b perfect h)
    (gap : ∀ i < L, Gap ((b+1)*(s+1)) K (C.before i) (C.after i)) :
    K * L * Fintype.card Ω ≤ K * mass h (C.before L) + L * 2^b * Fintype.card Ω := by
  suffices ∀ j ≤ L, K * j * Fintype.card Ω ≤
      K * mass h (C.before j) + j * 2^b * Fintype.card Ω from this L le_rfl
  intro j hj
  induction j with
  | zero => simp
  | succ j ih =>
    have next := gain below th (C.yes _ hj) (C.no _ hj) (gap _ hj)
    have m : mass h (C.after j) ≤ mass h (C.before (j+1)) :=
      sum_le_sum fun ω _ => inc _ _ (C.grow j hj ω)
    have step := next.trans (Nat.add_le_add_right (Nat.mul_le_mul_left K m) _)
    rw [mul_add] at step
    rw [Nat.mul_succ,add_mul, Nat.succ_mul, add_mul]
    have := ih (Nat.le_of_succ_le hj)
    omega

theorem many [Nonempty Ω] (C : Stages V Ω L) (run : All V s b)
    (gap : ∀ i < L, Gap ((b+1)*(s+1)) (L*L+1) (C.before i) (C.after i)) :
    L < 2^b := by
  obtain ⟨_,c,out⟩ := run
  obtain ⟨h,inc,below,th⟩ := transcript c out
  have total := accumulate C inc below th gap
  have sharper : mass h (C.before L) + Fintype.card Ω ≤ 2^b * Fintype.card Ω := by
    have le := sum_le_sum (s:=univ) (f:=fun ω => h (C.before L ω) + 1)
      (g:=fun _ => 2^b) (fun ω _ => below _)
    simpa [mass,sum_add_distrib,mul_comm] using le
  by_contra! le
  have small := sharper.trans (Nat.mul_le_mul_right _ le)
  have e := Nat.mul_le_mul_left (L*L+1) small
  rw [mul_add,← mul_assoc] at e
  have add : (L*L+1) * Fintype.card Ω = L*L*Fintype.card Ω + Fintype.card Ω := by
    rw [add_mul,one_mul]
  have a := Nat.mul_le_mul_right (Fintype.card Ω) (Nat.mul_le_mul_left L le)
  have pos := Fintype.card_pos (α:=Ω)
  omega

end Knowing.Inversions
