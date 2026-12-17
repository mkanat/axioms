import Knowing.NegativeGraphs

/-! # Almost one output bit per possible edge, on negative inputs -/

noncomputable section
namespace Knowing.CliqueBits
open Finset
open scoped Classical

open Blocks Fast Computability Batch
open scoped Knowing.SATBits
open ComplexityTheory RoundProof

variable {f : Pack} {u n : ℕ}

def Long (L : Set CliqueInstance) (f : Pack) (t : CliqueInstance → ℕ) :=
  ∀ N : ℕ, ∃ I : CliqueInstance, N ≤ I.1.1 ∧ I ∉ L ∧ I.2 ≤ I.1.1 ∧
    I.1.1 ≤ (t I)^2 ∧ (t I)^2 ≤ 9*I.1.1 ∧
    (I.1.1.choose 2 - (f I).length)^2 ≤ 100*I.1.1^3

theorem long_negative (ne : NP ≠ coNP) (fast : ComputableInPolyTime encodeClique raw f)
    (ok : agrees cliqueLanguage f) : Long cliqueLanguage f Prod.snd := by
  intro N
  obtain ⟨n,q,h⟩ := hard ne fast ok N
  obtain ⟨S,_,large⟩ := h.long
  have size := fits N n
  obtain ⟨a,b,c⟩ := size.range
  have big : N ≤ order (level N n) n := by
    have side := (large_side N n).1
    exact le_trans (by nlinarith) size.lower
  obtain ⟨v,t⟩ := counts (n:=n) q (store S)
  refine ⟨build n q (store S),v.symm ▸ big,h.no (level_pos _ _) _,?_,?_,?_,?_⟩
  · rw [v,t]
    exact c
  · rw [v,t]
    exact a
  · rw [v,t]
    exact b
  rw [v]
  exact (Nat.pow_le_pow_left (Nat.sub_le_sub_left large _) _).trans size.additive

variable {L : Set CliqueInstance} {t : CliqueInstance → ℕ} {K N : ℕ}

theorem fraction (v p K : ℕ) (big : 2 ≤ v)
    (short : (K+1)*p ≤ K*v.choose 2)
    (loss : (v.choose 2 - p)^2 ≤ 100*v^3) : v ≤ 1600*(K+1)^2 := by
  have sq : v^2 ≤ 4*v.choose 2 := by
    rw [show 4*v.choose 2 = 2*(2*v.choose 2) by ring,Nat.two_mul_choose_two]
    have h : v ≤ 2*(v-1) := by omega
    nlinarith [Nat.mul_le_mul_left v h]
  have a : v.choose 2 ≤ (K+1)*(v.choose 2 - p) := by
    rw [Nat.mul_sub]
    exact Nat.le_sub_of_add_le (by linarith)
  have b : v^2 ≤ 4*(K+1)*(v.choose 2 - p) := by linarith
  have bound : v*v^3 ≤ 1600*(K+1)^2*v^3 := by
    calc
      _ = (v^2)^2 := by ring
      _ ≤ (4*(K+1)*(v.choose 2-p))^2 := Nat.pow_le_pow_left b _
      _ = (4*(K+1))^2*(v.choose 2-p)^2 := mul_pow _ _ _
      _ ≤ (4*(K+1))^2*(100*v^3) := Nat.mul_le_mul_left _ loss
      _ = _ := by ring
  exact Nat.le_of_mul_le_mul_right bound (by positivity)

/-- The output constraint need hold only on a restricted range of thresholds. -/
theorem Long.excludes (h : Long L f t)
    (short : ∀ I : CliqueInstance, N ≤ I.1.1 → I ∉ L → I.2 ≤ I.1.1 →
      I.1.1 ≤ (t I)^2 → (t I)^2 ≤ 9*I.1.1 →
      (K+1)*(f I).length ≤ K*I.1.1.choose 2) : False := by
  obtain ⟨I,le,neg,ok,a,b,c⟩ := h (N+2+1600*(K+1)^2)
  have := fraction _ _ K (by omega) (short I (by omega) neg ok a b) c
  omega

theorem Long.no_saving (h : Long L f t) (small : saves L f K N) : False :=
  h.excludes (K:=K) (N:=N) (fun I size neg _ _ _ => small I size neg)

theorem clique_compression (f : CliqueInstance → List Bool) (B : Set (List Bool))
    (fast : ComputableInPolyTime encodeClique id f)
    (correct : ∀ I, f I ∈ B ↔ I ∈ cliqueLanguage) (K N : ℕ)
    (short : ∀ I : CliqueInstance, N ≤ I.1.1 → I ∉ cliqueLanguage → I.2 ≤ I.1.1 →
      I.1.1 ≤ I.2^2 → I.2^2 ≤ 9*I.1.1 →
      (K+1)*(f I).length ≤ K*I.1.1.choose 2) : NP = coNP := by
  by_contra ne
  have h := long_negative ne fast (fun I J eq => by rw [← correct,← correct,eq])
  exact h.excludes (K:=K) (N:=N) short

end Knowing.CliqueBits
