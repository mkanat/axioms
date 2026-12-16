import Knowing.TableCost
import Knowing.OracleClasses

/-!
# Uniform tests with unknown weights

The printer is given a unary length bound and the question. It supplies
the same number of features on the whole initial segment. The weights
exist only in the correctness assertion. The sign convention agrees with
the Walsh matrix (negative for a yes answer).
-/

noncomputable section
open Computability ComplexityTheory
namespace Knowing
open Fast Blocks Finset Table
open scoped Classical

def polarity (b : Bool) : ℝ := if b then -1 else 1

def PrintedTests (D : Word → Bool) :=
  ∃ d : ℕ → ℕ, E unary d ∧ ∃ U : ∀ n, Word → Fin (d n) → Bool, Point unary U ∧
    ∀ n, ∃ w : Fin (d n) → ℝ, ∀ x : Word, x.length ≤ n →
      0 < polarity (D x) * ((fun j => realBit (U n x j)) ⬝ᵥ w)

variable {D A : Word → Bool}

theorem PrintedTests.of_family {T : ℕ → Type} [∀ n, Code (T n)] [∀ n, Fintype (T n)]
    (small : Small unary T) (U : ∀ n, Word → T n → Bool) (time : Point unary U)
    (ok : ∀ n, ∃ w : T n → ℝ, ∀ x : Word, x.length ≤ n →
      0 < polarity (D x) * ((fun j => realBit (U n x j)) ⬝ᵥ w)) :
    PrintedTests D := by
  let f := fun n x (j : Fin (Fintype.card (T n))) => U n x (orderAll (T n) j)
  refine ⟨_,small.card,f,?_,?_⟩
  · let W := fun _ : ℕ => Word
    let c := fun x : Sigma W => Fintype.card (T x.1)
    have t : Small (indexed (extra unary W) c) (fun x => T x.1.1) :=
      (small.sets.up W).ix c
    exact functions (small.card.up W) ((E.ix time c).apply (t.atNumber (atIndex _ _)))
  intro n
  obtain ⟨w,h⟩ := ok n
  refine ⟨fun j => w (orderAll (T n) j),fun x len => ?_⟩
  have eq := Fintype.sum_equiv (orderAll (T n))
    (fun j => realBit (f n x j) * w (orderAll (T n) j))
    (fun j => realBit (U n x j) * w j) (fun _ => rfl)
  exact (show 0 < polarity (D x) *
    (∑ j, realBit (f n x j) * w (orderAll (T n) j)) by rw [eq]; exact h _ len)

theorem Fast.E.maxLength {f : Word → Word} (h : E Blocks.raw f) :
    ∃ b : ℕ → ℕ, E unary b ∧ ∀ n (x : Word), x.length ≤ n → (f x).length ≤ b n := by
  obtain ⟨p,le⟩ := h.length.bound
  have size : Sized unary (fun n => p.eval n) := ⟨p,fun n => by simp⟩
  obtain ⟨b,time,ok⟩ := size.majorant
  exact ⟨b,time,fun n x h => (le x).trans ((p.monotone_eval_nat h).trans (ok n))⟩

theorem PrintedTests.pull (tests : PrintedTests D)
    (red : PolyTimeManyOneReducible raw raw (language A) (language D)) :
    PrintedTests A := by
  obtain ⟨f,cost,yes⟩ := red
  have fast : E Blocks.raw f := ⟨f,cost,fun _ => rfl⟩
  obtain ⟨b,hb,le⟩ := fast.maxLength
  obtain ⟨d,hd,U,time,good⟩ := tests
  refine ⟨_,hd.pull b hb.write,fun n x => U (b n) (f x),?_,fun n => ?_⟩
  · exact ((time.pull b hb.write).up _).eval (fast.pull _ (inner _ _))
  obtain ⟨w,fit⟩ := good (b n)
  exact ⟨w,fun x h => by rw [Bool.eq_iff_iff.mpr (show A x = true ↔ D (f x) = true from yes x)]
                         exact fit _ (le _ _ h)⟩

end Knowing
