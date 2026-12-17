import Knowing.SearchSeparation

/-! # Full lower bounds against every classical estimator for a fixed circuit -/

noncomputable section
namespace Knowing.SparseQueries
open Finset
open scoped Classical

open MarkedOracle MarkedOracle.Hybrid

namespace Lower

variable {R C : Type} [Fintype R] [Nonempty R] [DecidableEq R]
    [Fintype C] [DecidableEq C] {j k m : ℕ} {ε : ℝ}

theorem large (j : ℕ) (ε : ℝ) (he : 0 < ε) (small : ε ≤ 1/128) :
    128 ≤ (↑(j+1:ℕ):ℝ)^2/ε := by
  have pos : (1:ℝ) ≤ ↑(j+1:ℕ) := by exact_mod_cast Nat.le_add_left 1 j
  rw [le_div_iff₀ he]
  nlinarith only [small,pos]

def fractionBad {A : Type} (good : (R → Option C) → A → Prop)
    (out : (R → Option C) → A) :=
  ((univ.filter fun x => ¬good x (out x)).card:ℝ) / Fintype.card (R → Option C)

/-- The circuit has j Grover iterations followed by one verification call. -/
theorem hard_probability (he : 0 < ε) (small : ε ≤ 1/128) (hk : 1 ≤ k)
    (size : Fintype.card R = 2*⌊(↑(j+1:ℕ):ℝ)^2 / ε / 8⌋₊*k)
    (wide : 256*((↑(j+1:ℕ):ℝ)^2/ε) ≤ columns C)
    (out : (R → Option C) → ℝ) (reads : Reads out (k*((↑(j+1:ℕ):ℝ)^2/ε)/16)) :
    ((↑(j+1:ℕ):ℝ)^2/ε/(32*columns C))^k ≤
    fractionBad (fun x y => |mass (final j x) (success R) - y| < ε) out := by
  have a := large j ε he small
  obtain ⟨_,lo,hi⟩ := floor_range a
  rw [fractionBad,le_div_iff₀ (by exact_mod_cast Fintype.card_pos (α:=R → Option C))]
  exact lower out (fun x y => |mass (final j x) (success R) - y| < ε) hk a lo hi size wide reads
    fun x S sc y => fail_probability (j:=j) (ε:=ε) x S y
      (at_least (j:=j) x S sc size he small lo hi)

theorem hard_state (he : 0 < ε) (small : ε ≤ 1/128) (hk : 1 ≤ k)
    (size : Fintype.card R = 2*⌊(↑(j+1:ℕ):ℝ)^2 / ε^2 / 8⌋₊*k)
    (wide : 256*((↑(j+1:ℕ):ℝ)^2/ε^2) ≤ columns C)
    (out : (R → Option C) → Vec R)
    (reads : Reads out (k*((↑(j+1:ℕ):ℝ)^2/ε^2)/16)) :
    ((↑(j+1:ℕ):ℝ)^2/ε^2/(32*columns C))^k ≤
    fractionBad (fun x y => gap (final j x) y < ε) out := by
  have he' : 0 < ε^2 := by positivity
  have sm : ε^2 ≤ 1/128 := by nlinarith
  have a := large j (ε^2) he' sm
  obtain ⟨_,lo,hi⟩ := floor_range a
  rw [fractionBad,le_div_iff₀ (by exact_mod_cast Fintype.card_pos (α:=R → Option C))]
  exact lower out (fun x y => gap (final j x) y < ε) hk a lo hi size wide reads
    fun x S sc v => fail_state (j:=j) (ε:=ε) x S v
      (at_least (j:=j) x S sc size he' sm lo hi)

end Lower

/-- A finite distribution of deterministic strategies. The two
bounds above apply to each fixed coin string under the same input law. -/
theorem Lower.average_coins {I : Type} [Fintype I] (p err : I → ℝ) {b : ℝ}
    (weights : ∀ i, 0 ≤ p i) (total : ∑ i, p i = 1)
    (each : ∀ i, b ≤ err i) : b ≤ ∑ i, p i * err i := by
  have le := sum_le_sum (s:=univ) fun i _ => mul_le_mul_of_nonneg_left (each i) (weights i)
  rwa [← sum_mul,total,one_mul] at le

end Knowing.SparseQueries
