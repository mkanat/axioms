import Knowing.EvidenceCost

/-! # A constant saving below one bit per triple collapses NP and coNP -/

noncomputable section
namespace Knowing.SATBits
open Finset
open scoped Classical

open Blocks Fast Computability ComplexityTheory Batch

variable {f : Pack} {K N : ℕ}

theorem count_cost {u : ℕ → ℕ} (h : E unary (fun i => 2^u i)) :
    Sized unary (fun i => 2^Width (u i)) := by
  apply (h.pow_const 12).bound.le
  intro i
  rw [width,mul_comm,pow_mul]

/-- If all negative batches admit this collision, a polynomial certificate
rules out one answer pattern on every input where verification succeeds. -/
theorem refute {u : ℕ → ℕ} (levelTime : E unary u)
    (sizeTime : E unary (fun i => 2^u i))
    (fast : ComputableInPolyTime encodeThreeSAT raw f) (ok : agrees f)
    (always : ∀ n (q : WalshBatch (Width (u n))), (∀ i, (q i).length ≤ n) →
      (∀ i, FormulaSAT.sat (q i) = false) → ∃ w, pass f n q w) :
    RefutePattern true FormulaSAT.sat includes := by
  let B := fun n => WalshBatch (Width (u n))
  let W := Proofs (Sigma B)
  have len := (levelTime.masks sizeTime.bound).card
  have pos (n) : 0 < Alphabet (u n) := by rw [alphabet]; positivity
  obtain ⟨read,budget,time,sized,onto⟩ := (read_witness len pos).up B
  have live := (time.up W).eval (inner _ W)
  have atLevel := (levelTime.up B).up W
  have size := ((sizeTime.up B).up W).bound
  have clock : E unary (fun n => n) := input unary
  have check := pass_cost fast atLevel size ((clock.up B).up W) ((inner unary B).up W) live
  refine ⟨_,width_cost levelTime,count_cost sizeTime,fun x l => target (read x l).2.2,
    fun x l => decide (pass f x.1 x.2 (read x l)),_,target_cost atLevel size live.snd.snd,
    check.decide,sized,?_,?_⟩
  · exact fun _ _ yes => sound ok (of_decide_eq_true yes)
  rintro ⟨n,q⟩ ⟨bounds,negative⟩
  obtain ⟨w,yes⟩ := always n q bounds negative
  obtain ⟨l,cost,eq⟩ := onto ⟨n,q⟩ w
  exact ⟨l,cost,decide_eq_true (eq.symm ▸ yes)⟩

theorem scale_cost (K N : ℕ) : E unary (scale K N) := by
  have h : E unary (fun n => n) := input unary
  exact (fixed (4096*(K+1))).mul ((h.add (fixed N)).add (fixed 2))

theorem collapse (fast : ComputableInPolyTime encodeThreeSAT raw f) (ok : agrees f)
    (short : saves f K N) : NP = coNP := by
  have s := scale_cost K N
  have h := refute s.clog s.round fast ok (fun n => supply short (side_bound K N n))
  exact (Compression.pull h (Tape.formula.complete.2 _ Book.complete.1)).target includes_time

/-- No assumption on the complexity, or even decidability, of the target.
The length bound applies only to NO instances, from any fixed threshold. -/
theorem sat_compression (f : ThreeSATInstance → List Bool) (B : Set (List Bool))
    (fast : ComputableInPolyTime encodeThreeSAT id f)
    (correct : ∀ F, f F ∈ B ↔ F.IsSatisfiable) (K N : ℕ)
    (short : ∀ F : ThreeSATInstance, N ≤ F.numVars → ¬F.IsSatisfiable →
      (K+1)*(f F).length ≤ K*F.numVars.choose 3) : NP = coNP :=
  collapse fast (fun F G eq => by rw [← correct,← correct,eq]) (K:=K) (N:=N) short

end Knowing.SATBits
