import Knowing.RecoverSets

/-! # Every polynomial size occurs at arbitrarily large cutoffs -/

noncomputable section
namespace Knowing.Compression
open Finset
open scoped Classical

open Blocks Fast Batch Computability ComplexityTheory

variable {D : Word → Bool} {R : Related} {f : Encoder} {b : Bool}

theorem arbitrarily_large (diff : NP ≠ coNP)
    (hard : IsNPHard raw (language D)) (cl : Classes R)
    (fast : E encodeBitChunks f) (sep : Separates D b R f)
    (X : ℕ → Type) [∀ n, Fintype (X n)] (poly : Sized unary (fun n => Fintype.card (X n)))
    (N : ℕ) : ∃ n ≥ N, Family D R f n (X n) := by
  by_contra! fail
  obtain ⟨k,ks,hit⟩ := cl.few
  obtain ⟨K,clk,hk⟩ := ks.majorant
  obtain ⟨M,clock,hm⟩ := poly.majorant
  let cut := fun n => n + N
  have shift : E unary cut := (show E unary id from input unary).add (fixed N)
  have cap := clock.pull cut shift.write
  have count := ((clk.pull cut shift.write).mul cap).succ
  apply diff
  suffices h : RefutePattern true D (single b) from
    (pull h (hard _ Book.complete.1)).target (single_fast b)
  refine refute_of_supply cl.fast fast sep cap count.clog count.round.bound ?_
  intro n q le no
  by_contra bad
  apply fail (cut n) (Nat.le_add_left ..)
  refine family_of_failure cl (hit (cut n)) ((hm _).trans (Nat.le_succ _)) ?_
    (fun i => (le i).trans (Nat.le_add_right _ _)) no bad
  simp only [Masks,Fintype.card_fun,Fintype.card_fin,Fintype.card_bool]
  exact (Nat.mul_le_mul (hk _) (hm _)).trans_lt (Nat.le_pow_clog (by decide) _)

theorem negative_family (diff : NP ≠ coNP)
    (hard : IsNPHard raw (language D)) (cl : Classes R)
    (fast : E encodeBitChunks f) (sep : Separates D b R f)
    {m : ℕ → ℕ} (poly : Sized unary m)
    (N : ℕ) : ∃ n ≥ N, Family D R f n (Fin (m n)) :=
  arbitrarily_large diff hard cl fast sep (fun n => Fin (m n)) (by simpa) N

end Knowing.Compression
