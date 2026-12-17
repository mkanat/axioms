import Knowing.AdviceHadamard
import Knowing.AdvicePadding
import Mathlib.Data.Nat.Pairing

/-! # One sequence defeats every decoder in a countable family infinitely often -/

noncomputable section
namespace Knowing.AffineAdvice
open Finset
open Matrix
open scoped Classical ComplexOrder

open Batch

variable {r d : ℕ} {J : Type} [Fintype J] [DecidableEq J]

/-- The decoder can inspect all d extra input bits. -/
abbrev Decoder (r d : ℕ) (J : Type) [Fintype J] :=
  Masks (r+1) → Masks d → Experiment (Register r) J

def reduced (D : Decoder r d J) (x : Masks (r+1)) :=
  marginal fun z => (D x z).read

def meanSuccess (D : Decoder r d J) (R : Operator (Register r)) (a : Masks (r+1))
    (s : Bool) :=
  (∑ x, ∑ z, (D x z).probability R (affine a s x)) /
    ((Fintype.card (Masks (r+1)):ℝ) * Fintype.card (Masks d))

theorem mean_eq (D : Decoder r d J) {R : Operator (Register r)} (state : State R)
    (a : Masks (r+1)) (s : Bool) :
    meanSuccess D R a s = accuracy (reduced D) R a s := by
  simp only [meanSuccess,accuracy,reduced,marginal_success,Experiment.observed _ state,←sum_div]
  simp only [div_eq_mul_inv,_root_.mul_inv_rev]
  ring

def passes (D : Decoder r d J) (a : Masks (r+1)) (s : Bool) :=
  moment (reduced D) a 2 ≤ 1 ∧ s = offset (moment (reduced D) a 3)

theorem defeats (D : Decoder r d J) {a : Masks (r+1)} {s : Bool} (h : passes D a s)
    {R : Operator (Register r)} (state : State R) :
    meanSuccess D R a s ≤ 1 - error := by
  rw [mean_eq D state,h.2]
  exact select _ _ h.1 state

/-- At length n we use r n + 1 advice qubits and allow d n padding bits.
The universal countable list may use different work spaces at each length. -/
abbrev Label (r : ℕ → ℕ) := ∀ n : ℕ, Masks (r n + 1) × Bool

/-- Choosing labels by two comparisons gives matching pointwise
achievability and average hardness on the designated rows. -/
theorem diagonal (r d : ℕ → ℕ) (W : ℕ → ℕ → Type)
    [∀ i n, Fintype (W i n)] [∀ i n, DecidableEq (W i n)]
    (D : ∀ i n, Decoder (r n) (d n) (W i n)) :
    ∃ L : Label r,
      (∀ n, passes (D n.unpair.1 n) (L n).1 (L n).2) ∧
      (∀ n, ∃ R : Operator (Register (r n)), State R ∧
        ∀ x, (circuit x).probability R (affine (L n).1 (L n).2 x) = 1 - error) ∧
      ∀ i k : ℕ, ∃ n ≥ k, ∀ R, State R →
        meanSuccess (D i n) R (L n).1 (L n).2 ≤ 1 - error := by
  have hit (n : ℕ) : ∃ z : Masks (r n + 1) × Bool,
      passes (D n.unpair.1 n) z.1 z.2 := by
    obtain ⟨a,ha⟩ := small (reduced (D n.unpair.1 n)) (capacity _).le
    exact ⟨(a,offset (moment (reduced (D n.unpair.1 n)) a 3)),ha,rfl⟩
  choose L ok using hit
  refine ⟨L,ok,fun n => ?_,fun i k => ?_⟩
  · exact ⟨advice (L n).1 (L n).2,valid _ _,fun x => circuit_answer _ x _⟩
  · refine ⟨Nat.pair i k,Nat.right_le_pair i k,fun R state => ?_⟩
    have h := ok (Nat.pair i k)
    rw [Nat.unpair_pair] at h
    exact defeats _ h state

end Knowing.AffineAdvice
