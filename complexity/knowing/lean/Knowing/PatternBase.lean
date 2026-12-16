import Knowing.LT1

/-! # Answer patterns computable one entry at a time -/

noncomputable section
open Computability ComplexityTheory
namespace Knowing
open Fast Blocks Batch Finset
open scoped Classical

abbrev WalshBatch (r : ℕ) := Masks r → Word
abbrev Patterns := ∀ r : ℕ, Masks r × Masks r → Bool

def PatternComparable (D : Word → Bool) (H : Patterns) :=
  ∃ r : ℕ → ℕ, E unary r ∧ Sized unary (fun n => 2^r n) ∧
    ∃ R : ∀ n, WalshBatch (r n) → Masks (r n), Point unary R ∧
      ∀ n q, (∀ z, (q z).length ≤ n) → ∃ z, D (q z) ≠ H (r n) (z,R n q)

variable {D A : Word → Bool} {H : Patterns}

theorem PatternComparable.pull (h : PatternComparable D H)
    (red : PolyTimeManyOneReducible raw raw (language A) (language D)) :
    PatternComparable A H := by
  obtain ⟨f,time,yes⟩ := red
  have fast : E Blocks.raw f := ⟨f,time,fun _ => rfl⟩
  obtain ⟨b,hb,bound⟩ := fast.maxLength
  obtain ⟨r,a,s,R,t,ok⟩ := h
  have clk := a.pull b hb.write
  have size := ((a.pow_two s).pull b hb.write).bound
  let B := fun n => WalshBatch (r (b n))
  let G := fun x : Sigma B => Masks (r (b x.1))
  have dom : Small (extra unary B) G := (clk.masks size).sets.up B
  refine ⟨_,clk,size,fun n q => R (b n) (f ∘ q),?_,fun n q le => ?_⟩
  · have words := ((inner unary B).up G).apply (inner _ _)
    exact ((t.pull b hb.write).up B).eval (dom.tabulate (fast.pull _ words))
  obtain ⟨z,no⟩ := ok (b n) (f ∘ q) (fun z => bound _ _ (le z))
  exact ⟨z,by rw [Bool.eq_iff_iff.mpr (show A (q z) = true ↔ D (f (q z)) = true from yes _)]
              exact no⟩

end Knowing
