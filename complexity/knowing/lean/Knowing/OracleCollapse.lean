import Knowing.OracleClasses

/-!
# Parallel and logarithmically many adaptive NP queries

For the hard implication it suffices to simulate one function. It
returns the entire answer vector to a batch of row questions. Every
possible transcript determines one output, so the logarithmic budget
gives a uniformly printable list. The correct transcript is never
needed in order to build the list.
-/

noncomputable section
open Computability ComplexityTheory
namespace Knowing
open Fast Blocks Hash Finset
open scoped Classical

variable {f : BinaryFunction} {D : Word → Bool}

theorem fp_iff : f ∈ FP ↔ E raw f := by
  refine ⟨fun a => ⟨_,a,fun _ => rfl⟩,?_⟩
  exact fun a => a.machine

theorem fp_parallel (h : f ∈ FP) : f ∈ FPparallel := by
  refine ⟨Book.counter,Book.verifier,fun _ => [],nil,fun x _ => f x,?_,fun _ => rfl⟩
  exact (fp_iff.mp h).up _

theorem fp_log (h : f ∈ FP) : f ∈ FPlog := by
  refine ⟨Book.counter,Book.verifier,fun _ => 0,fixed _,⟨0,by simp⟩,fun _ _ => [],
    fun x _ => f x,fixed _,?_,fun _ => rfl⟩
  exact (fp_iff.mp h).up _

theorem parallel_eq (same : P = NP) : FPparallel = FP := by
  apply Set.Subset.antisymm _ (fun _ => fp_parallel)
  rintro f ⟨D,hD,q,fast,post,cost,eq⟩
  have a : D ∈ P := same.symm ▸ hD
  exact fp_iff.mpr ((cost.eval (fast.answers a)).congr fun _ => (eq _).symm)

theorem adaptive_eq (same : P = NP) : FPlog = FP := by
  apply Set.Subset.antisymm _ (fun _ => fp_log)
  rintro f ⟨D,hD,n,steps,_,ask,post,hask,hpost,eq⟩
  have a : D ∈ P := same.symm ▸ hD
  have next : Point raw (replyStep D ask) :=
    (inner raw (fun _ => Word)).concat ((E.runBool hask a).write)
  have done := fixed_step steps (fixed ([] : Word)) next steps.bound (by
    intro i j le
    change (transcript D ask i j).length ≤ n i
    rwa [length_transcript])
  exact fp_iff.mpr ((hpost.eval done).congr fun _ => (eq _).symm)

theorem adaptive_list (h : f ∈ FPlog) :
    ∃ L : Word → Finset Word, E raw L ∧ ∀ w, f w ∈ L w := by
  obtain ⟨D,_,n,steps,⟨_,budget⟩,ask,post,_,out,eq⟩ := h
  have all := steps.allBits (log_budget budget)
  let u := fun i => (univ : Finset (Bits (n i)))
  have a := all.sets.image (f:=fun i x => post i (assignment x))
    ((out.over u).eval ((steps.over u).assignment (item _ _)))
  refine ⟨_,a,fun w => ?_⟩
  obtain ⟨x,hx⟩ := assignment_word (transcript D ask w (n w)) (length_transcript ..)
  exact mem_image.mpr ⟨x,mem_univ _,by rw [hx,← eq]⟩

theorem list_of_simulation (h : FPparallel ⊆ FPlog) (hD : D ∈ NP) : ListsAnswers D := by
  obtain ⟨g,cost,spec⟩ := totalRows
  have asks : (fun x => (g x).map D) ∈ FPparallel :=
    ⟨D,hD,g,cost,fun _ b => b,inner raw (fun _ => Word),fun _ => rfl⟩
  obtain ⟨L,fast,ok⟩ := adaptive_list (h asks)
  exact ⟨_,fast.pull encodeBitChunks (input _),fun q => by simpa [spec] using ok (encodeBitChunks q)⟩

theorem lists_inP (h : D ∈ P) : ListsAnswers D := by
  have answers := rowsInput.answers h
  exact ⟨_,answers.one,fun _ => mem_singleton_self _⟩

theorem lists_answers_iff : ListsAnswers Book.counter ↔ P = NP :=
  ⟨equal_of_answers,fun h => lists_inP (Book.search_iff.mp h)⟩

theorem parallel_simulation_iff : FPparallel ⊆ FPlog ↔ P = NP :=
  ⟨fun h => equal_of_answers (list_of_simulation h Book.verifier),
    fun h => by rw [parallel_eq h,adaptive_eq h]⟩

theorem parallel_eq_log_iff : FPparallel = FPlog ↔ P = NP :=
  ⟨fun h => parallel_simulation_iff.mp h.subset,fun h => (parallel_eq h).trans (adaptive_eq h).symm⟩

end Knowing
