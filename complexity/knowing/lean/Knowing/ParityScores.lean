import Knowing.PowerSeparation
import Knowing.PairScores

/-!
# A strict loss for any nonzero sum of a few parity signs

The weights are arbitrary real numbers. The machine will only evaluate
the supplied Boolean test. The weights and the parity supports are
used for the proof of existence and never have to be printed.
-/

noncomputable section
namespace Knowing.Feedback
open Batch Hash Finset Pairs
open scoped Classical

variable {m k : ℕ}

def score (A : Finset (Bits m)) (w : Bits m → ℝ) (x : Masks m) :=
  ∑ s ∈ A, w s * (sign (parity s x) : ℝ)

def Trapped (b : ℕ) (test : Masks m → Bool) :=
  ∃ (A : Finset (Bits m)) (w : Bits m → ℝ), A.card ≤ b ∧ ∅ ∉ A ∧
    (∃ s ∈ A, w s ≠ 0) ∧ ∀ x, test x = true → 0 ≤ score A w x

def sequence (p y : Masks k) (i : Fin m) := row p i.val ⬝ᵥ y

theorem sequence_parity (s : Bits m) (p y : Masks k) :
    parity s (sequence p y) = value (labels m p) s ⬝ᵥ y := by
  rw [value,sum_dotProduct]
  rfl

theorem readCoefficient (A : Finset (Bits m)) (w : Bits m → ℝ) (p v : Masks k) :
    ∑ y : Masks k, score A w (sequence p y) * (sign (v ⬝ᵥ y) : ℝ) =
      ∑ s ∈ A, w s * (if value (labels m p) s = v then (Fintype.card (Masks k):ℝ) else 0) := by
  simp only [score,sum_mul,sequence_parity,mul_assoc]
  rw [sum_comm]
  refine sum_congr rfl fun s _ => ?_
  rw [← mul_sum]
  congr 1
  have eq := congrArg (fun z : ℤ => (z:ℝ)) (products (value (labels m p) s) v)
  simpa only [Int.cast_sum,Int.cast_mul,Int.cast_ite,Int.cast_natCast,Int.cast_zero] using eq

theorem negative {A : Finset (Bits m)} {w : Bits m → ℝ} (p : Masks k) (proper : ∅ ∉ A)
    (nonzero : ∃ s ∈ A, w s ≠ 0)
    (sep : Set.InjOn (value (labels m p)) ↑(insert ∅ A)) :
    ∃ y, score A w (sequence p y) < 0 := by
  have mean : ∑ y : Masks k, score A w (sequence p y) = 0 := by
    have h := readCoefficient A w p 0
    have z : sign (false) = 1 := rfl
    have notZero (s : Bits m) (hs : s ∈ A) : value (labels m p) s ≠ 0 := by
      intro bad
      have same : s = ∅ := sep (mem_insert_of_mem hs) (mem_insert_self ..) (by simpa [value] using bad)
      exact proper (same ▸ hs)
    have eq : ∑ s ∈ A, w s *
        (if value (labels m p) s = 0 then (Fintype.card (Masks k):ℝ) else 0) = 0 :=
      sum_eq_zero (fun s hs => by rw [ite_eq_right (notZero _ hs),mul_zero])
    rw [eq] at h
    simpa [Bool.zero_eq_false,z] using h
  by_contra! no
  have zero := (sum_eq_zero_iff_of_nonneg (fun i _ => no i)).mp mean
  obtain ⟨s,hs,non⟩ := nonzero
  have h := readCoefficient A w p (value (labels m p) s)
  rw [sum_eq_zero (fun i hi => by rw [zero i hi,zero_mul]),sum_eq_single_of_mem s hs] at h
  · exact (mul_ne_zero non (by simp : (if value (labels m p) s = value (labels m p) s
      then (Fintype.card (Masks k):ℝ) else 0) ≠ 0)) h.symm
  intro t ht ne
  rw [ite_eq_right (fun eq => ne (sep (mem_insert_of_mem ht) (mem_insert_of_mem hs) eq)),mul_zero]

theorem Trapped.reject {b : ℕ} {test : Masks m → Bool} (h : Trapped b test)
    (hk : 0 < k) (room : (b+1)^2*m < 2^k) : ∃ p y : Masks k, test (sequence p y) = false := by
  obtain ⟨A,w,small,proper,nonzero,protect⟩ := h
  have bound : (insert ∅ A).card ≤ b+1 := by rw [card_insert_of_notMem proper]; omega
  obtain ⟨p,sep⟩ := separates_labels (insert ∅ A) hk
    ((Nat.mul_le_mul_right m (Nat.pow_le_pow_left bound 2)).trans_lt room)
  obtain ⟨y,loss⟩ := negative p proper nonzero sep
  exact ⟨p,y,Bool.eq_false_iff.mpr fun yes => loss.not_ge (protect _ yes)⟩

end Knowing.Feedback
