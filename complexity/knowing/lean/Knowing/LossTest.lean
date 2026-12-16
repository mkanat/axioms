import Knowing.PowerCost
import Knowing.ParityScores
import Knowing.PatternClass
import Knowing.NarrowList

/-!
# Using a hidden parity score as a test of proposed reply sheets

The procedure sees a batch and a proposed reply sheet. It must accept
the true sheet. On each batch, all its accepted sheets must have
nonnegative score for some nonzero, centered, sparse Fourier polynomial.
Only the test itself has a computational requirement.
-/

noncomputable section
open Computability ComplexityTheory
namespace Knowing
open Blocks Batch Fast Feedback Finset
open scoped Classical

def LossTest (D : Word → Bool) :=
  ∃ m b : ℕ → ℕ, E unary m ∧ E unary b ∧
    ∃ A : ∀ n, Requests (m n) × Masks (m n) → Bool, Point unary A ∧
      ∀ n q, (∀ j, (q j).length ≤ n) →
        A n (q,D ∘ q) = true ∧ Trapped (b n) (fun y => A n (q,y))

namespace Feedback

def sample (m : ℕ) {r : ℕ} (q : WalshBatch r) : Requests m :=
  fun i => q (addr r i.val)

def output (m : ℕ) {r : ℕ} (a : Masks r) : Masks m :=
  fun i => bit r (addr r i.val,a)

def loss {r m : ℕ} (test : Requests m × Masks m → Bool) (q : WalshBatch r) (a : Masks r) :=
  if test (sample m q,output m a) then 1 else 0

def chooseLabel {r m : ℕ} (test : Requests m × Masks m → Bool) (q : WalshBatch r) : Masks r :=
  argmin univ univ_nonempty (loss test q)

theorem mismatch {m k : ℕ} (test : Requests m × Masks m → Bool) (q : WalshBatch (2*k))
    (size : m ≤ 2^(2*k)) {D : Word → Bool}
    (truth : test (sample m q,D ∘ sample m q) = true)
    (rejected : ∃ p y : Masks k, test (sample m q,sequence p y) = false) :
    ∃ z, D (q z) ≠ bit (2*k) (z,chooseLabel test q) := by
  obtain ⟨p,y,no⟩ := rejected
  obtain ⟨a,shape⟩ := allPairs (show 2*k/2 = k by omega) p y
  have eq : output m a = sequence p y := funext fun i => by
    rw [output,shape,index_addr (i.isLt.trans_le size)]
    rfl
  have min : loss test q (chooseLabel test q) ≤ loss test q a :=
    least _ univ_nonempty (loss test q) _ (mem_univ a)
  by_contra! all
  have same : output m (chooseLabel test q) = D ∘ sample m q :=
    funext fun i => (all _).symm
  simp [loss,same,truth,eq,no] at min

variable {I : Type} {e : I → Word} {r m : I → ℕ} {q : ∀ i, WalshBatch (r i)}
  {a : ∀ i, Masks (r i)} {A : ∀ i, Requests (m i) × Masks (m i) → Bool}

theorem sample_time (u : E e m) (w : E e r) (h : E e q) :
    E e (fun i => sample (m i) (q i)) :=
  functions u ((h.ix m).apply ((w.ix m).addr (atIndex _ _).val))

theorem output_time (u : E e m) (w : E e r) (h : E e a) :
    E e (fun i => output (m i) (a i)) :=
  functions u (((bit_cost.pull _ w.write).ix m).eval
    (((w.ix m).addr (atIndex _ _).val).pair (h.ix m)))

theorem price (u : E e m) (w : E e r) (h : E e q) (t : Point e A)
    (dom : Small e (fun i => Masks (r i))) :
    E e (fun i => chooseLabel (A i) (q i)) := by
  let V := fun i => (univ : Finset (Masks (r i)))
  have sheet := output_time (u.over V) (w.over V) (item _ _)
  have batch := (sample_time u w h).over V
  have answer := (t.over V).eval (batch.pair sheet)
  exact dom.sets.argmin (fun _ => univ_nonempty) (f:=fun i => loss (A i) (q i))
    (answer.test.choose (fixed 1) (fixed 0))


theorem excludePatterns {D : Word → Bool} {m k : ℕ → ℕ}
    {A : ∀ n, Requests (m n) × Masks (m n) → Bool}
    (u : E unary m) (clk : E unary k) (few : Sized unary (fun n => 2^k n))
    (room : ∀ n, m n ≤ 2^(2*k n)) (cost : Point unary A)
    (good : ∀ n q, (∀ j, (q j).length ≤ n) →
      A n (q,D ∘ q) = true ∧ ∃ p y : Masks (k n), A n (q,sequence p y) = false) :
    PatternComparable D Feedback.bit := by
  let r := fun n => 2*k n
  have w : E unary r := (fixed 2).mul clk
  have bound : Sized unary (fun n => 2^r n) :=
    (few.pow 2).le fun n => by unfold r; rw [mul_comm 2,pow_mul]
  let B := fun n => WalshBatch (r n)
  refine ⟨r,w,bound,fun n q => chooseLabel (A n) q,
    price (u.up B) (w.up B) (inner _ _) (cost.up B) ((w.masks bound).sets.up B),fun n q le => ?_⟩
  obtain ⟨yes,no⟩ := good n (sample (m n) q) (fun i => le _)
  exact mismatch (A n) q (room n) yes no

def width (m b : ℕ) := Nat.clog 2 ((b+1)^2*m+1)+1

theorem room (m b : ℕ) : (b+1)^2*m < 2^width m b :=
  (Nat.lt_succ_self _).trans_le
    ((Nat.le_pow_clog (by decide) _).trans (Nat.pow_le_pow_right (by decide) (Nat.le_succ _)))

theorem space (m b : ℕ) : m ≤ 2^(2*width m b) :=
  ((Nat.le_mul_of_pos_left m (by positivity : 0 < (b+1)^2)).trans (room m b).le).trans
    (Nat.pow_le_pow_right (by decide) (by omega))

theorem widths {m b : ℕ → ℕ} (u : E unary m) (t : E unary b) :
    E unary (fun n => width (m n) (b n)) ∧ Sized unary (fun n => 2^width (m n) (b n)) := by
  have size := (t.succ.sq.mul u).succ
  exact ⟨size.clog.succ,(size.round.mul (fixed 2)).bound.le fun n => by
    unfold width; rw [pow_succ]⟩

end Feedback

theorem LossTest.patterns {D : Word → Bool} (h : LossTest D) :
    PatternComparable D Feedback.bit := by
  obtain ⟨m,b,u,t,A,cost,good⟩ := h
  obtain ⟨clk,few⟩ := widths u t
  apply Feedback.excludePatterns u clk few (fun n => space _ _) cost
  intro n q le
  obtain ⟨truth,trap⟩ := good n q le
  exact ⟨truth,trap.reject (Nat.succ_pos _) (room _ _)⟩

theorem equal_of_loss_test (h : LossTest Book.counter) : P = NP :=
  equal_of_outputs (h.patterns.outputs bit_cost)

end Knowing
