import Knowing.EdgeProof

/-! # From a collision on each negative batch to equality of NP and coNP -/

noncomputable section
namespace Knowing.CliqueBits
open Finset
open scoped Classical

open Blocks Fast Computability Batch
open scoped Knowing.SATBits
open ComplexityTheory RoundProof

variable {f : Pack} {u n : ℕ}

theorem count_cost {l : ℕ → ℕ} (h : E unary (fun i => 2^l i)) :
    Sized unary (fun i => 2^Width (l i)) := by
  apply (h.pow_const 8).bound.le
  intro i
  rw [width,mul_comm,pow_mul]

theorem refute {l : ℕ → ℕ} (levelTime : E unary l)
    (sizeTime : E unary (fun i => 2^l i))
    (fast : ComputableInPolyTime encodeClique raw f) (ok : agrees cliqueLanguage f)
    (always : ∀ n (q : WalshBatch (Width (l n))), (∀ i, (q i).length ≤ n) →
      (∀ i, FormulaSAT.sat (q i) = false) → ∃ w, pass f n q w) :
    RefutePattern true FormulaSAT.sat SATBits.includes := by
  let B := fun n => WalshBatch (Width (l n))
  let W := Proofs (Sigma B)
  obtain ⟨read,budget,time,sized,onto⟩ := (reader levelTime sizeTime.bound).up B
  have live := (time.up W).eval (inner _ W)
  have atLevel := (levelTime.up B).up W
  have size := ((sizeTime.up B).up W).bound
  have clock : E unary (fun n => n) := input unary
  have check := pass_cost fast atLevel size ((clock.up B).up W) ((inner unary B).up W) live
  refine ⟨_,(places levelTime).card,count_cost sizeTime,fun x l => target (read x l).2.2,
    fun x l => decide (pass f x.1 x.2 (read x l)),_,target_cost atLevel live.snd.snd,
    check.decide,sized,?_,?_⟩
  · exact fun _ _ yes => sound ok (of_decide_eq_true yes)
  rintro ⟨n,q⟩ ⟨bounds,negative⟩
  obtain ⟨w,yes⟩ := always n q bounds negative
  obtain ⟨l,cost,eq⟩ := onto ⟨n,q⟩ w
  exact ⟨l,cost,decide_eq_true (eq.symm ▸ yes)⟩

theorem scale_cost (N : ℕ) : E unary (scale N) := by
  have h : E unary (fun n => n) := input unary
  exact (h.add (fixed N)).add (fixed 1024)

theorem level_cost (N : ℕ) : E unary (level N) :=
  (fixed 4).mul (scale_cost N).clog

theorem side_cost (N : ℕ) : E unary (fun n => 2^level N n) :=
  ((scale_cost N).round.pow_const 4).congr (fun n => (level_eq N n).symm)

end Knowing.CliqueBits
