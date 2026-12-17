import Knowing.SearchEdges
import Mathlib.Combinatorics.SimpleGraph.Extremal.Turan

/-! # The loss forced by independent edge coordinates on NO graphs -/

noncomputable section
namespace Knowing.CliqueBits
open Finset
open scoped Classical

open Computability SimpleGraph

variable {v r p t : ℕ}

theorem missing (G : SimpleGraph (Fin v)) [DecidableRel G.Adj]
    (free : G.CliqueFree (r+1)) (pos : 0 < r) (le : p ≤ G.edgeFinset.card) :
    v^2 ≤ 2*r*(v.choose 2 - p) + r*v := by
  have high := le.trans free.card_edgeFinset_le
  rw [Fintype.card_fin] at high
  have bound := (Nat.mul_le_mul_left (2*r) high).trans mul_turanNumber_le
  have base : 2*v.choose 2 + v = v^2 := by
    rw [Nat.two_mul_choose_two,Nat.mul_sub,Nat.mul_one,sq]
    exact Nat.sub_add_cancel (by nlinarith)
  have mul := congrArg (r * ·) base
  have eq : (r-1)*v^2 + v^2 = r*v^2 := by
    rw [← Nat.succ_mul,show (r-1).succ = r by omega]
  have lo : 2*r*v.choose 2 ≤ 2*r*((v.choose 2 - p) + p) :=
    Nat.mul_le_mul_left _ (by omega)
  linarith only [bound,mul,eq,lo]

theorem ceiling (G : SimpleGraph (Fin v)) [DecidableRel G.Adj]
    (no : ((⟨v,G⟩,t) : CliqueInstance) ∉ cliqueLanguage)
    (le : p ≤ G.edgeFinset.card)
    (big : 36 ≤ v) (bottom : v ≤ t^2) (top : t^2 ≤ 9*v) :
    v^3 ≤ 144*(v.choose 2 - p)^2 := by
  have mid : 2 ≤ t := by nlinarith
  have cap : 2*t ≤ v := by nlinarith
  have free : G.CliqueFree (t-1+1) := by
    rw [Nat.sub_add_cancel (by omega)]
    exact fun s h => no ⟨s,h⟩
  let d := v.choose 2 - p
  have a := missing G free (by omega) le
  have b : v^2 ≤ 4*t*d := by
    change v^2 ≤ 2*(t-1)*d + (t-1)*v at a
    nlinarith [Nat.mul_le_mul_right v cap,Nat.mul_le_mul_right d (Nat.sub_le t 1),
      Nat.mul_le_mul_right v (Nat.sub_le t 1)]
  have c : v^3*v ≤ 144*d^2*v := by
    calc
      _ = (v^2)^2 := by ring
      _ ≤ (4*t*d)^2 := Nat.pow_le_pow_left b _
      _ = 16*t^2*d^2 := by ring
      _ ≤ 16*(9*v)*d^2 := by gcongr
      _ = _ := by ring
  exact Nat.le_of_mul_le_mul_right c (by omega)

end Knowing.CliqueBits
