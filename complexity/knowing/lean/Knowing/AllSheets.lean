import Knowing.NegativeBatches

/-!
# At logarithmic batch length no sheet can be excluded

The first k positions of a recurrence of width k are its freely chosen
seed. There is no loss in prescribing every answer on a short batch.
-/

noncomputable section
open Computability ComplexityTheory
namespace Knowing
open Fast Blocks Batch Feedback Finset
open scoped Classical

namespace Feedback
open Matrix

theorem firstRows {k : ℕ} (p : Masks k) (i : ℕ) (lt : i < k) (j : Fin k) :
    row p i j = decide (j.val = i) := by
  induction i generalizing j with
  | zero => simp [row,initial]
  | succ i ih =>
    have small : i < k := by omega
    rw [row,pow_succ,← vecMul_vecMul,← row,vecMul,dotProduct,
      sum_eq_single_of_mem ⟨i,small⟩ (mem_univ _)]
    · simp [ih small,shift,lt,Bool.mul_eq_and]
    intro a _ ne
    have diff : a.val ≠ i := fun e => ne (Fin.ext e)
    simp [ih small,diff,Bool.mul_eq_and,Bool.zero_eq_false]

theorem prescribed {k : ℕ} (p y : Masks k) : sequence (m:=k) p y = y := by
  funext i
  rw [sequence,dotProduct,sum_eq_single_of_mem i (mem_univ _)]
  · simp [firstRows p _ i.isLt,Bool.mul_eq_and]
  intro j _ ne
  have diff : j.val ≠ i.val := fun e => ne (Fin.ext e)
  simp [firstRows p _ i.isLt,diff,Bool.mul_eq_and,Bool.zero_eq_false]

end Feedback

def HardAll (cert : Bool) (D : Word → Bool) :=
  ∀ m : ℕ → ℕ, E unary m → Sized unary (fun n => 2^m n) →
    ∀ A : Objections m, Quick A → SoundSheets D A →
    ∀ limit : ℕ → ℕ, E unary limit → ∀ N, ∃ n ≥ N, ∃ q,
      (∀ i, (q i).length ≤ n) ∧ (∀ i, D (q i) = false) ∧
      ∀ x w, Budget cert (limit n) w → A n w (q,x) = true

theorem hard_all_iff {cert : Bool} : HardAll cert Book.counter ↔ ¬Target cert := by
  constructor
  · intro h equal
    obtain ⟨V,b,time,clk,sound,get⟩ := equal.noProofs
    have pass : SoundSheets Book.counter (noTest V) := by
      intro n w q _
      cases h : V (q 0) w with
      | false => simp [noTest,h]
      | true => simp [noTest,h,sound _ _ h]
    obtain ⟨n,_,q,le,no,all⟩ := h _ (fixed 1) (constSized (2^1)) _ (noQuick time) pass b clk 0
    obtain ⟨w,size,yes⟩ := get n _ (le 0) (no 0)
    have bad := all (fun _ => true) w size
    simp [noTest,yes] at bad
  intro different m clk few A t pass limit time N
  have room (n) : m n ≤ 2^(2*m n) := by
    have := Nat.lt_two_pow_self (n:=m n)
    exact this.le.trans (Nat.pow_le_pow_right (by decide) (by omega))
  obtain ⟨n,large,q,size,no,all⟩ :=
    hard_recurrences different clk clk few room t pass time N
  refine ⟨n,large,q,size,no,?_⟩
  intro x w short
  simpa only [prescribed] using all 0 x w short

theorem all_tests_iff : HardAll false Book.counter ↔ P ≠ NP := hard_all_iff

theorem all_proofs_iff : HardAll true Book.counter ↔ NP ≠ coNP := hard_all_iff

end Knowing
