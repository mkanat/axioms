import Knowing.BatchSaving

/-! # Uniform consequence of OR or AND cross-composition and polynomial compression -/

noncomputable section
namespace Knowing.Compression
open Finset
open scoped Classical

open Blocks Fast Computability ComplexityTheory

def side (b : Bool) (Q : Set Word) := if b then Q else Qᶜ

/-- The Boolean selects OR (true) or AND (false). The parameter belongs
to the encoded instance. It need not be computed by the verifier. -/
def Crosses (D : Word → Bool) (b : Bool) (Q : Set Word) (param : Word → ℕ) :=
  ∃ (R : Related) (g : Encoder) (p : Polynomial ℕ), Classes R ∧ E encodeBitChunks g ∧
    (∀ l, l ≠ [] → Together R l → (g l ∈ side b Q ↔ ∃ x ∈ l, D x = b)) ∧
    ∀ n l, l ≠ [] → (∀ x ∈ l, x.length ≤ n) → Together R l →
      param (g l) ≤ p.eval (n + Nat.clog 2 l.length)

def Compressible (Q : Set Word) (param : Word → ℕ) :=
  ∃ (h : Word → Word) (B : Set Word) (p : Polynomial ℕ),
    E raw h ∧ (∀ x, h x ∈ B ↔ x ∈ Q) ∧ ∀ x, (h x).length ≤ p.eval (param x)

theorem kernel {D : Word → Bool} {b : Bool} {Q : Set Word} {param : Word → ℕ}
    (hard : IsNPHard raw (language D)) (cross : Crosses D b Q param)
    (shrink : Compressible Q param) : NP = coNP := by
  obtain ⟨R,g,p,cl,time,good,le⟩ := cross
  obtain ⟨h,B,q,clk,eq,small⟩ := shrink
  have transfer (x) : h x ∈ side b B ↔ x ∈ side b Q := by
    cases b <;> simp [side,eq]
  apply saving (b:=b) (B:=side b B) (f:=h ∘ g) hard cl (clk.pull _ time)
  · intro t v pos pairs _
    have same : Together R (List.ofFn v) := by simpa [Together,List.mem_ofFn] using pairs
    rw [Function.comp_apply,transfer,good _ (List.ne_nil_of_length_pos (by simpa using pos)) same]
    simp [List.mem_ofFn]
  refine ⟨0,q.comp p,fun n l ne size rel _ => ?_⟩
  rw [pow_zero,one_mul,pow_one,Polynomial.eval_comp]
  exact (small _).trans (q.monotone_eval_nat (le n l ne size rel))

theorem sat_kernel {b : Bool} {Q : Set Word} {param : Word → ℕ}
    (cross : Crosses FormulaSAT.sat b Q param) (shrink : Compressible Q param) :
    NP = coNP := kernel Tape.formula.complete.2 cross shrink

end Knowing.Compression
