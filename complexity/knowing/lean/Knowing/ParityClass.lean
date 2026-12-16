import Knowing.LinearCost

/-!
# Hidden parities of efficiently printed tests

In the batch version the printer may inspect all d+1 questions before
choosing its table of d features. The unknown parity may change with
the entire batch. A dependence among rows still predicts one parity
of the answers.
-/

noncomputable section
open Computability ComplexityTheory
namespace Knowing
open Blocks Fast XorRows Batch
open scoped Classical

def PrintedParity (D : Word → Bool) :=
  ∃ d : ℕ → ℕ, E unary d ∧ ∃ V : ∀ n, Word → Masks (d n), Point unary V ∧
    ∀ n, ∃ w, ∀ x : Word, x.length ≤ n → D x = V n x ⬝ᵥ w

def BatchParity (D : Word → Bool) :=
  ∃ d : ℕ → ℕ, E unary d ∧ ∃ V : ∀ n, Requests (d n+1) → Data (d n), Point unary V ∧
    ∀ n q, (∀ i, (q i).length ≤ n) → ∃ w, ∀ i, D (q i) = V n q i ⬝ᵥ w

variable {D : Word → Bool}

theorem PrintedParity.batch (h : PrintedParity D) : BatchParity D := by
  obtain ⟨d,clk,V,time,fit⟩ := h
  let B := fun n => Requests (d n+1)
  let k := fun x : Sigma B => d x.1+1
  have q := ((inner unary B).ix k).apply (atIndex _ _)
  refine ⟨d,clk,fun n q i => V n (q i),
    functions (clk.succ.up B) (((time.up B).ix k).eval q),fun n q le => ?_⟩
  obtain ⟨w,ok⟩ := fit n
  exact ⟨w,fun i => ok _ (le i)⟩

theorem BatchParity.chosen (h : BatchParity D) : ChosenParity D := by
  obtain ⟨d,clk,V,time,fit⟩ := h
  let B := fun n => Requests (d n+1)
  have dep := (clk.up B).relation time
  refine ⟨_,clk.succ,fun n q => (relation (V n q),false),dep.pair (fixed false),
    fun n q le => ⟨(dependent _).1,?_⟩⟩
  obtain ⟨w,ok⟩ := fit n q le
  have e : D ∘ q = fun i => V n q i ⬝ᵥ w := funext ok
  rw [e]
  exact total _ _

theorem printed_parity_of_p (h : D ∈ P) : PrintedParity D := by
  let t := fun _ : ℕ => Word
  have b := (inner unary t).runBool h
  refine ⟨_,fixed 1,fun _ x _ => D x,functions (fixed 1) (b.ix _),
    fun _ => ⟨fun _ => true,fun x _ => ?_⟩⟩
  simp [dotProduct,Bool.mul_eq_and]

theorem batch_parity_iff : BatchParity Book.counter ↔ P = NP :=
  ⟨fun h => parity_iff.mp h.chosen,
    fun h => (printed_parity_of_p (Book.search_iff.mp h)).batch⟩

theorem printed_parity_iff : PrintedParity Book.counter ↔ P = NP :=
  ⟨fun h => batch_parity_iff.mp h.batch,fun h => printed_parity_of_p (Book.search_iff.mp h)⟩

end Knowing
