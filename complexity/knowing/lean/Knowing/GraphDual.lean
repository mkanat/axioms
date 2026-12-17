import Knowing.CliqueBits

/-! # Independent Set and Vertex Cover with no change in vertex count -/

noncomputable section
namespace Knowing.CliqueBits
open Finset
open scoped Classical

open Blocks Fast Computability Batch
open scoped Knowing.SATBits
open ComplexityTheory RoundProof

variable {f : Pack} {u n : ℕ}

theorem independent_long (ne : NP ≠ coNP)
    (fast : ComputableInPolyTime encodeIndependentSet raw f)
    (ok : agrees independentSetLanguage f) :
    Long independentSetLanguage f Prod.snd := by
  have time := computableInPolyTime_cliqueToIndependentSet.comp fast
  have keep : agrees cliqueLanguage (f ∘ cliqueToIndependentSet) := by
    intro I J eq
    rw [← cliqueToIndependentSet_mem_iff,← cliqueToIndependentSet_mem_iff J]
    exact ok _ _ eq
  intro N
  obtain ⟨I,big,no,a,b,c,d⟩ := long_negative ne time keep N
  exact ⟨cliqueToIndependentSet I,big,mt (cliqueToIndependentSet_mem_iff I).mp no,a,b,c,d⟩

theorem cover_long (ne : NP ≠ coNP)
    (fast : ComputableInPolyTime encodeIndependentSet raw f)
    (ok : agrees vertexCoverLanguage f) :
    Long vertexCoverLanguage f (fun I => I.1.1 - I.2) := by
  have time := computableInPolyTime_independentSetToVertexCover.comp fast
  have keep : agrees independentSetLanguage (f ∘ independentSetToVertexCover) := by
    intro I J eq
    rw [← independentSetToVertexCover_mem_iff,← independentSetToVertexCover_mem_iff J]
    exact ok _ _ eq
  intro N
  obtain ⟨I,big,no,a,b,c,d⟩ := independent_long ne time keep N
  have same : independentSetToVertexCover I = (I.1,I.1.1-I.2) := by
    rw [independentSetToVertexCover_def,ite_eq_right (not_lt_of_ge a)]
  refine ⟨independentSetToVertexCover I,?_,mt (independentSetToVertexCover_mem_iff I).mp no,
    ?_,?_,?_,?_⟩
  · rw [same]
    exact big
  · rw [same]
    exact Nat.sub_le _ _
  · simp only [same,Nat.sub_sub_self a]
    exact b
  · simp only [same,Nat.sub_sub_self a]
    exact c
  have eq : (independentSetToVertexCover I).1.1 = I.1.1 := by rw [same]
  rw [eq]
  exact d

theorem independent_compression (f : IndependentSetInstance → List Bool) (B : Set (List Bool))
    (fast : ComputableInPolyTime encodeIndependentSet id f)
    (correct : ∀ I, f I ∈ B ↔ I ∈ independentSetLanguage) (K N : ℕ)
    (short : ∀ I : IndependentSetInstance, N ≤ I.1.1 → I ∉ independentSetLanguage →
      I.2 ≤ I.1.1 → I.1.1 ≤ I.2^2 → I.2^2 ≤ 9*I.1.1 →
      (K+1)*(f I).length ≤ K*I.1.1.choose 2) : NP = coNP := by
  by_contra ne
  have h := independent_long ne fast (fun I J eq => by rw [← correct,← correct,eq])
  exact h.excludes (K:=K) (N:=N) short

theorem cover_compression (f : SimpleGraph.FinGraph × ℕ → List Bool) (B : Set (List Bool))
    (fast : ComputableInPolyTime encodeIndependentSet id f)
    (correct : ∀ I, f I ∈ B ↔ I ∈ vertexCoverLanguage) (K N : ℕ)
    (short : ∀ I : SimpleGraph.FinGraph × ℕ, N ≤ I.1.1 → I ∉ vertexCoverLanguage →
      I.2 ≤ I.1.1 → I.1.1 ≤ (I.1.1 - I.2)^2 → (I.1.1 - I.2)^2 ≤ 9*I.1.1 →
      (K+1)*(f I).length ≤ K*I.1.1.choose 2) : NP = coNP := by
  by_contra ne
  have h := cover_long ne fast (fun I J eq => by rw [← correct,← correct,eq])
  exact h.excludes (K:=K) (N:=N) short

end Knowing.CliqueBits
