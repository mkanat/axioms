import Knowing.PatternQueries
import Knowing.OracleClasses

/-!
# Excluding any one of a succinct family of answer patterns

Both the labels and the positions have r bits. The number of labels
is polynomial in the length cutoff. The prediction can depend on all
questions, while a single entry of the pattern matrix must be computable
from the width and two indices in time polynomial in the width.
-/

noncomputable section
open Computability ComplexityTheory
namespace Knowing
open Blocks Fast Finset Batch
open scoped Classical

variable {D : Word → Bool} {H : Patterns}

theorem PatternComparable.outputs (h : PatternComparable Book.counter H) (bit : Point unary H) :
    ListsOutputs := by
  intro I e T U _ _ _ _ d s v f valid read
  obtain ⟨q,cost,eq,b,size,bound⟩ := d.compilePatterns s valid read bit
  obtain ⟨r,a,small,R,time,wrong⟩ := h
  obtain ⟨n,clk,fits⟩ := size.fit a small
  have w := a.pull n clk.write
  have m : Small e (fun i => Masks (r (n i))) := (a.masks small).sets.pull n clk.write
  let B := fun i => T i → Masks (r (n i))
  let ask := fun i (c : B i) (z : Masks (r (n i))) => q ⟨⟨i,r (n i)⟩,c,z⟩
  let answer := fun i (c : B i) => R (n i) (ask i c)
  have u : Point e answer := ((time.pull n clk.write).up B).eval (Small.patternBatch cost w m)
  refine ⟨_,u.shortlist d w m,fun i y unique => (Hash.shortlist _).2 y ?_⟩
  intro c bad
  obtain ⟨z,no⟩ := wrong (n i) (ask i c) (fun z => (bound i _ c z).trans (fits i))
  apply no
  change Book.counter (q ⟨⟨i,r (n i)⟩,c,z⟩) = H _ (z,answer i c)
  rw [bad,Bool.eq_iff_iff,eq]
  constructor
  · rintro ⟨w,ok,yes⟩
    have same := (unique (f i w)).mp ⟨w,ok,rfl⟩
    rwa [same] at yes
  intro yes
  obtain ⟨w,ok,same⟩ := (unique y).mpr rfl
  exact ⟨w,ok,by rwa [same]⟩

theorem pattern_of_p (easy : D ∈ P)
    (two : ∃ k z a b, H k (z,a) ≠ H k (z,b)) : PatternComparable D H := by
  obtain ⟨k,z,a,b,diff⟩ := two
  let B := fun _ : ℕ => WalshBatch k
  let R := fun (_ : ℕ) (q : WalshBatch k) => if D (q z) = H k (z,a) then b else a
  have x := ((inner unary B).apply (fixed z)).runBool easy
  refine ⟨_,fixed k,constSized _,R,(x.eq (fixed _)).choose (fixed b) (fixed a),
    fun n q _ => ⟨z,?_⟩⟩
  unfold R
  split
  · next h => exact h ▸ diff
  next h => exact h

theorem pattern_iff (bit : Point unary H) (two : ∃ k z a b, H k (z,a) ≠ H k (z,b)) :
    PatternComparable Book.counter H ↔ P = NP :=
  ⟨fun h => equal_of_outputs (h.outputs bit),fun h => pattern_of_p (Book.search_iff.mp h) two⟩

theorem equal_of_pattern_hard (h : PatternComparable D H) (bit : Point unary H)
    (hard : PolyTimeManyOneReducible raw raw (language Book.counter) (language D)) : P = NP :=
  equal_of_outputs ((h.pull hard).outputs bit)

end Knowing
