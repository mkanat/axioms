import Knowing.PairMargin

/-!
# A polynomial-time integer kernel with hidden real features

The diagonal and the squared norm of the fitting weights have
polynomial bounds. Only the pair function is required to be fast.
The dot-product representation is allowed to change with the cutoff.
-/

noncomputable section
open Computability ComplexityTheory
namespace Knowing
open Blocks Fast Batch Finset Pairs
open scoped Classical

def KernelTest (D : Word → Bool) :=
  ∃ K : Word → Word → ℤ, Point raw K ∧
    ∃ W L : ℕ → ℕ, E unary W ∧ E unary L ∧ ∀ n,
      (∀ x : Word, x.length ≤ n → K x x ≤ (L n : ℤ)) ∧
      ∃ (J : Type) (s : Finset J) (U : Word → J → ℝ) (w : J → ℝ),
        ∑ a ∈ s, w a^2 ≤ (W n:ℝ) ∧
        (∀ x y : Word, x.length ≤ n → y.length ≤ n →
          (K x y : ℝ) = ∑ a ∈ s, U x a * U y a) ∧
        ∀ x : Word, x.length ≤ n → 1 ≤ (Pairs.sign (D x) : ℝ) * ∑ a ∈ s, w a * U x a

variable {D : Word → Bool}

theorem KernelTest.pairs (h : KernelTest D) : PairScores D := by
  obtain ⟨K,cost,W,L,wcost,lcost,ok⟩ := h
  apply PairScores.of_kernel cost (wcost.mul lcost)
  intro n r many q le
  obtain ⟨diag,J,s,U,w,short,gram,fit⟩ := ok n
  exact win (U:=fun i => U (q i)) (fun i j => gram _ _ (le i) (le j))
    w (fun i => fit _ (le i)) short (fun i => diag _ (le i)) many

theorem Fast.E.fromRaw {I : Type} {e : I → Word} {x : I → Word}
    (h : E e x) {B : Type} [Code B] {f : Word → B} (k : E Blocks.raw f) :
    E e (fun i => f (x i)) := k.pull _ h

theorem kernel_of_p (h : D ∈ P) : KernelTest D := by
  have e := ((input raw).runBool h).sign
  let W := fun _ : Word => Word
  refine ⟨fun a b => Pairs.sign (D a) * Pairs.sign (D b),
    (e.up W).zmul ((inner raw W).fromRaw e),_,_,fixed 1,fixed 1,fun _ => ?_⟩
  constructor
  · intro x _
    cases b : D x <;> norm_num [Pairs.sign,b]
  refine ⟨Unit,{()},fun x _ => Pairs.sign (D x),fun _ => 1,by simp,?_,?_⟩
  · intros; simp
  intro x _
  cases b : D x <;> norm_num [Pairs.sign,b]

theorem kernel_iff : KernelTest Book.counter ↔ P = NP :=
  ⟨fun h => equal_of_scores h.pairs,fun h => kernel_of_p (Book.search_iff.mp h)⟩

theorem pairs_iff : PairScores Book.counter ↔ P = NP :=
  ⟨equal_of_scores,fun h => (kernel_iff.mpr h).pairs⟩

end Knowing
