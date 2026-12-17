import Knowing.PairedProfiles
import Knowing.EdgeCollapse

/-! # The class consequence for a successful profile collision procedure -/

noncomputable section
namespace Knowing.GuardProfile
open Finset
open scoped Classical

open Blocks Fast Computability CliqueBits Batch ComplexityTheory
open scoped Knowing.SATBits

abbrev Tests (g : ℕ) := Position (Fin g)
abbrev Width (g : ℕ) := Fintype.card (Tests g)
variable {g : ℕ} {cert : Bool} {f : Pack}

def sheet (S : Finset (Tests g)) : Masks (Width g) :=
  fun i => decide (orderAll (Tests g) i ∈ S)

def sample (q : WalshBatch (Width g)) : Tests g → Word :=
  fun j => q (sheet {j})

theorem single_bit (j : Tests g) (S : Finset (Tests g)) :
    SATBits.includes (Width g) (sheet {j},sheet S) = true ↔ j ∈ S := by
  rw [SATBits.includes,decide_eq_true_eq]
  constructor
  · intro h
    simpa [sheet] using h ((orderAll (Tests g)).symm j)
  intro h i hi
  have e : orderAll (Tests g) i = j := by simpa [sheet] using hi
  simpa [sheet,e] using h

def refutes (f : Pack) (q : WalshBatch (Width g)) (y : Masks (Width g)) :=
  ∃ b L, collision f (sample q) b L ∧ y = sheet (marked b L)

theorem refutes.bad (ok : agrees cliqueLanguage f) {q : WalshBatch (Width g)}
    {y : Masks (Width g)} (hit : refutes f q y) :
    ∃ z, FormulaSAT.sat (q z) ≠ SATBits.includes (Width g) (z,y) := by
  obtain ⟨b,L,h,rfl⟩ := hit
  by_contra! all
  apply h.missing ok
  ext j
  rw [truths,mem_filter, and_iff_right (mem_univ _),sample,all,single_bit]

def procedure (cert : Bool) (f : Pack) (m : ℕ → ℕ) :=
  Can cert (extra unary (fun n => WalshBatch (Width (m n))))
    (fun x => (∀ z, (x.2 z).length ≤ x.1) ∧ (∀ z, FormulaSAT.sat (x.2 z) = false))
    (A:=fun x => Masks (Width (m x.1))) (fun x y => refutes f x.2 y)

/-- The time condition here concerns the procedure that outputs a mask
with a certified collision. It needs a successful run only on negative batches. -/
theorem consequence {m : ℕ → ℕ} (clk : E unary (fun n => Width (m n)))
    (few : Sized unary (fun n => 2^Width (m n))) (ok : agrees cliqueLanguage f)
    (run : procedure cert f m) : Target cert := by
  have refute : RefutePattern cert FormulaSAT.sat SATBits.includes := by
    refine ⟨_,clk,few,Can.weaken run (fun i h => h) ?_⟩
    exact fun _ _ h _ => refutes.bad ok h
  exact (Compression.pull refute (Tape.formula.complete.2 _ Book.complete.1)).target
    SATBits.includes_time

theorem proof_collapse {m : ℕ → ℕ} (clk : E unary (fun n => Width (m n)))
    (few : Sized unary (fun n => 2^Width (m n))) (ok : agrees cliqueLanguage f)
    (run : procedure true f m) : NP = coNP := consequence clk few ok run

theorem search_collapse {m : ℕ → ℕ} (clk : E unary (fun n => Width (m n)))
    (few : Sized unary (fun n => 2^Width (m n))) (ok : agrees cliqueLanguage f)
    (run : procedure false f m) : P = NP := consequence clk few ok run

end Knowing.GuardProfile
