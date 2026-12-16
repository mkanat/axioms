import Knowing.LossTest

/-!
# The opposite direction as a limitation on all efficient tests

Suppose P and NP differ. Give a test a batch of questions and a proposed
answer sheet. If it always passes the truth, arbitrarily far out there
must be a batch on which it passes every binary recurrence of a chosen
short width.
-/

noncomputable section
open Computability ComplexityTheory
namespace Knowing
open Fast Blocks Batch Feedback Finset
open scoped Classical

variable {m k : ℕ → ℕ} {A : ∀ n, Requests (m n) × Masks (m n) → Bool}

def Passes (D : Word → Bool) (A : ∀ n, Requests (m n) × Masks (m n) → Bool) :=
  ∀ n q, (∀ j, (q j).length ≤ n) → A n (q,D ∘ q) = true

theorem all_recurrences (different : P ≠ NP)
    (u : E unary m) (clk : E unary k) (few : Sized unary (fun n => 2^k n))
    (room : ∀ n, m n ≤ 2^(2*k n)) (cost : Point unary A)
    (pass : Passes Book.counter A) (N : ℕ) :
    ∃ n ≥ N, ∃ q, (∀ j, (q j).length ≤ n) ∧ ∀ p y : Masks (k n), A n (q,sequence p y) = true := by
  by_contra! no
  let f := fun n => n+N
  have id : E unary (fun n => n) := input unary
  have t : E unary f := id.add (fixed N)
  apply different
  apply equal_of_outputs
  refine PatternComparable.outputs (Feedback.excludePatterns
    (u.pull f t.write) (clk.pull f t.write) (((clk.pow_two few).pull f t.write).bound)
    (fun n => room (f n)) (cost.pull f t.write) ?_) bit_cost
  intro n q le
  have valid : ∀ j, (q j).length ≤ f n := fun j => (le j).trans (Nat.le_add_right _ _)
  refine ⟨pass _ _ valid,?_⟩
  obtain ⟨p,y,notYes⟩ := no (f n) (Nat.le_add_left ..) q valid
  exact ⟨p,y,by simpa using notYes⟩

namespace Feedback

def exactTest (D : Word → Bool) (_ : ℕ) (a : Requests 1 × Masks 1) :=
  decide (a.2 0 = D (a.1 0))

theorem exactCost {D : Word → Bool} (h : D ∈ P) : Point unary (exactTest D) := by
  have a := inner unary (fun _ => Requests 1 × Masks 1)
  exact ((a.snd.apply (fixed 0)).eq ((a.fst.apply (fixed 0)).runBool h)).decide

theorem loss_of_p {D : Word → Bool} (h : D ∈ P) : LossTest D := by
  refine ⟨_,_,fixed 1,fixed 1,_,exactCost h,fun n q _ => ⟨by simp [exactTest],?_⟩⟩
  let w := (Pairs.sign (D (q 0)):ℝ)
  refine ⟨{{0}},fun _ => w,by simp,by simp,⟨{0},by simp,?_⟩,fun x yes => ?_⟩
  · cases e : D (q 0) <;> simp [w,Pairs.sign,e]
  have eq : x 0 = D (q 0) := by simpa [exactTest] using yes
  simpa [score,parity,w,eq] using mul_self_nonneg w

end Feedback

theorem loss_test_iff : LossTest Book.counter ↔ P = NP :=
  ⟨equal_of_loss_test,fun h => loss_of_p (Book.search_iff.mp h)⟩

end Knowing
