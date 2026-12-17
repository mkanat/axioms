import Knowing.CollisionCheck

/-! # Transporting potentially partial certified exclusions along a many-one reduction -/

noncomputable section
namespace Knowing.Compression
open Finset
open scoped Classical

open Blocks Fast Batch Computability ComplexityTheory

variable {D A : Word → Bool} {H : Patterns} {cert : Bool}

/-- The promise of success concerns only negative batches. Reduction
preserves both this promise and the unconditional validity of every reply. -/
theorem pull (h : RefutePattern cert D H)
    (red : PolyTimeManyOneReducible raw raw (language A) (language D)) :
    RefutePattern cert A H := by
  obtain ⟨f,time,yes⟩ := red
  have eq (x : Word) : A x = D (f x) := Bool.eq_iff_iff.mpr (yes x)
  have fast : E Blocks.raw f := ⟨f,time,fun _ => rfl⟩
  obtain ⟨b,hb,bound⟩ := fast.maxLength
  obtain ⟨r,a,s,run⟩ := h
  have clk := a.pull b hb.write
  have size := ((a.pow_two s).pull b hb.write).bound
  let B := fun n => WalshBatch (r (b n))
  let G := fun x : Sigma B => Masks (r (b x.1))
  have dom : Small (extra unary B) G := (clk.masks size).sets.up B
  have words := ((inner unary B).up G).apply (inner _ _)
  let tag := fun x : Sigma B => (⟨b x.1,f ∘ x.2⟩ : Σ n, WalshBatch (r n))
  have next := run.pull tag (((hb.up B).pair (dom.tabulate (fast.pull _ words))).write)
  refine ⟨_,clk,size,next.weaken ?_ ?_⟩
  · rintro ⟨n,q⟩ ⟨fit,no⟩
    exact ⟨fun i => bound _ _ (fit i),fun i => (eq _).symm.trans (no i)⟩
  rintro ⟨n,q⟩ x ok fit
  obtain ⟨z,bad⟩ := ok (fun i => bound _ _ (fit i))
  exact ⟨z,fun good => bad ((eq _).symm.trans good)⟩

end Knowing.Compression
