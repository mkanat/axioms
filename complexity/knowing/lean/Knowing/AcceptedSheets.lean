import Knowing.PrintFeedbackCost

/-!
# A characterization of P ≠ NP by simultaneous false positives

Fix a polynomial batch length and a polynomial reciprocal bias. One
polynomial-size multiset of answer sheets per length cutoff suffices,
chosen before the test. On arbitrarily large cutoffs, each efficient test
that always accepts the truth has to pass that entire multiset on some
batch. The batch can depend on the test. No claim is made about finding it.
-/

noncomputable section
open Computability ComplexityTheory
namespace Knowing
open Blocks Batch Fast Feedback Finset
open scoped Classical

def AcceptsSmallBias (D : Word → Bool) :=
  ∀ m b : ℕ → ℕ, E unary m → E unary b →
    ∃ t : ℕ → ℕ, E unary t ∧ (∀ n, 0 < t n) ∧
    ∃ X : ∀ n, Fin (t n) → Masks (m n), E unary X ∧ (∀ n, BiasedAtMost (b n) (X n)) ∧
    ∀ A : ∀ n, Requests (m n) × Masks (m n) → Bool,
      Point unary A → Passes D A → ∀ N, ∃ n ≥ N, ∃ q,
        (∀ i, (q i).length ≤ n) ∧ ∀ j, A n (q,X n j) = true

namespace Feedback

def lengthBits (m b : ℕ) := Nat.clog 2 ((b+1)*m+2)

theorem lengthBits_spec (m b : ℕ) :
    0 < lengthBits m b ∧ b*m ≤ 2^lengthBits m b ∧ m ≤ 2^(2*lengthBits m b) := by
  have h : (b+1)*m+2 ≤ 2^lengthBits m b := Nat.le_pow_clog (by decide) _
  refine ⟨(Nat.lt_clog_iff_pow_lt (by decide)).mpr (by simp; omega),?_,?_⟩
  · rw [add_mul,one_mul] at h
    omega
  refine le_trans ?_ (Nat.pow_le_pow_right (by decide : 0 < 2)
    (show lengthBits m b ≤ 2*lengthBits m b by omega))
  rw [add_mul,one_mul] at h
  omega

theorem fixedFamily {m b : ℕ → ℕ} (u : E unary m) (t : E unary b) :
    let k := fun n => lengthBits (m n) (b n)
    let f := fun n => samples (m n) (k n)
    E unary k ∧ E unary (fun n => 2^k n) ∧
    E unary (fun n => Fintype.card (Seeds (k n))) ∧
    (∀ n, 0 < Fintype.card (Seeds (k n))) ∧
    E unary f ∧ (∀ n, BiasedAtMost (b n) (f n)) := by
  have len := (t.succ.mul u).add (fixed 2)
  refine ⟨len.clog,len.round,len.round.sq.congr (fun _ => (seeds_card _).symm),
    fun _ => by rw [seeds_card]; positivity, u.samples len.clog len.round,fun n => ?_⟩
  exact samples_bias _ _ _ (lengthBits_spec _ _).1 (lengthBits_spec _ _).2.1

theorem forced (different : P ≠ NP) : AcceptsSmallBias Book.counter := by
  intro m b u t
  obtain ⟨clk,few,count,pos,printed,balanced⟩ := fixedFamily u t
  refine ⟨_,count,pos,_,printed,balanced,?_⟩
  intro A time pass N
  obtain ⟨n,large,q,size,yes⟩ := all_recurrences different u clk few.bound
    (fun _ => (lengthBits_spec _ _).2.2) time pass N
  refine ⟨n,large,q,size,fun j => ?_⟩
  exact yes _ _

theorem impossible_of_p {D : Word → Bool} (easy : D ∈ P) : ¬ AcceptsSmallBias D := by
  intro h
  obtain ⟨t,_,pos,X,_,bias,yes⟩ := h _ _ (fixed 1) (fixed 2)
  obtain ⟨n,_,q,_,accept⟩ := yes _ (exactCost easy) (fun _ _ _ => by simp [exactTest]) 0
  have fixedBit (j : Fin (t n)) : X n j 0 = D (q 0) := by simpa [exactTest] using accept j
  have bad := bias n {0} (singleton_nonempty _)
  have := pos n
  cases e : D (q 0) <;> simp [parity,fixedBit,Pairs.sign,e] at bad <;> omega

end Feedback

theorem accepted_iff : AcceptsSmallBias Book.counter ↔ P ≠ NP :=
  ⟨fun h same => impossible_of_p (Book.search_iff.mp same) h,Feedback.forced⟩

end Knowing
