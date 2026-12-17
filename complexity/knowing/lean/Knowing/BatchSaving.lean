import Knowing.Distillation

/-! # Choosing one polynomial arity for a power saving -/

noncomputable section
namespace Knowing.Compression
open Finset
open scoped Classical

open Blocks Fast Batch Computability ComplexityTheory

variable {D : Word → Bool} {b : Bool} {R : Related} {f : Encoder} {B : Set Word}

/-- The integer d expresses a bound of the form
t^(d/(d+1)) times a polynomial in n + ceil(log₂ t).
For d = 0 this is the usual cross-composition bound. -/
def Saving (D : Word → Bool) (R : Related) (f : Encoder) :=
  ∃ (d : ℕ) (p : Polynomial ℕ), ∀ n (l : List Word), l ≠ [] →
    (∀ x ∈ l, x.length ≤ n) → Together R l → (∀ x ∈ l, D x = false) →
      (f l).length^(d+1) ≤ l.length^d * p.eval (n + Nat.clog 2 l.length)

theorem choose_count (p : Polynomial ℕ) : ∃ t, E unary t ∧ ∀ n : ℕ,
    p.eval (n + Nat.clog 2 (t n)) < t n := by
  let a := fun x : widthArg ℕ => p.eval (x.1 + x.2)
  have cost : Sized (widthInput unary) a := by
    refine ⟨p,fun x => p.monotone_eval_nat ?_⟩
    change _ ≤ (put (unary x.1,x.2)).length
    rw [pair_length,length_nat]
    change _ ≤ 6*(unary x.1).length + 3*x.2 + 1
    simp only [length_unary]
    omega
  have time : E unary (fun n => n) := input unary
  obtain ⟨u,clock,bound⟩ := cost.fit time.succ.clog time.succ.round.bound
  exact ⟨_,clock.succ,fun n => Nat.lt_succ_of_le (bound n)⟩

theorem Saving.bound (h : Saving D R f) : ∃ t, Sized unary t ∧ Short D R f t := by
  obtain ⟨d,p,small⟩ := h
  obtain ⟨t,clock,large⟩ := choose_count p
  refine ⟨t,clock.bound,fun n l len size rel no => ?_⟩
  have pos : 0 < t n := Nat.zero_lt_of_lt (large n)
  have le := small n l (List.ne_nil_of_length_pos (len.symm ▸ pos)) size rel no
  rw [len] at le
  by_contra! ge
  have eq := Nat.pow_le_pow_left ge (d+1)
  rw [pow_succ (t n)] at eq
  exact (Nat.not_lt_of_le (eq.trans le))
    (Nat.mul_lt_mul_of_pos_left (large n) (pow_pos pos d))

theorem saving (hard : IsNPHard raw (language D)) (cl : Classes R)
    (fast : E encodeBitChunks f) (ok : Promise D b R f B)
    (small : Saving D R f) : NP = coNP := by
  obtain ⟨_,poly,le⟩ := small.bound
  exact promise_compression hard cl fast ok poly le

end Knowing.Compression
