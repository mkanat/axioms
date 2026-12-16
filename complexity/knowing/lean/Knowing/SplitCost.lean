import Knowing.AlphabetCode
import Knowing.RandomClique

/-! # A finite circuit lower bound for CLIQUE via two half-symbols -/

noncomputable section
namespace Knowing.Packing.Split
open Finset Inversions
open scoped Classical

open Cslib.Circuits.Monotone.RealWPluck Fintype

variable {l n k s b A : ℕ}

def needed (l : ℕ) := 2 * hrQ 2 l + checks (hrBits 2 l)

def space (l A : ℕ) :=
  2 * A * hrQ 2 l * radix (hrBits 2 l) + 4 * checks (hrBits 2 l)

theorem projection (big : 10 ≤ l) (pos : 0 < A) (role : needed l ≤ k)
    (room : space l A ≤ n-k) (fit : k ≤ n) :
    fitsCopies n k l (Fin A × Fin A) := by
  let : Fintype (Alphabet l) := Fintype.ofEquiv _ (letter l)
  have ca : card (Alphabet l) = hrQ 2 l := by
    rw [← card_congr (letter l),Fintype.card_fin]
  have width : 0 < hrBits 2 l := by unfold hrBits; omega
  obtain ⟨J,inst,a,ok,small⟩ := whole (binary l) width ca (hrD 2 l)
  have bound : 2 * card (Alphabet l) + card J ≤ k := by
    rw [ca]
    exact le_trans (Nat.add_le_add_left small _) role
  have budget : 2*A*card (Alphabet l)*radix (hrBits 2 l)+4*card J ≤ n-k := by
    rw [ca]
    exact le_trans (Nat.add_le_add_left (Nat.mul_le_mul_left _ small) _) room
  have g := fragment_pack a (askAt big)
    (B:=bits (hrN 2 l)) (fun i x => question_bit (atRow big) i ((binary l).symm x))
    pos bound budget fit
  rw [correct big ok] at g
  exact g

theorem cost (big : 10 ≤ l) (enough : 2^b ≤ A^2) (role : needed l ≤ k)
    (room : space l A ≤ n-k) (fit : k ≤ n) (solve : solves n k s b) :
    4^l ≤ 2*s := by
  have pos : 0 < A := by
    by_contra! bad
    simp [Nat.eq_zero_of_le_zero bad] at enough
  have size : 2^b ≤ card (Fin A × Fin A) := by simpa [sq] using enough
  exact cost_copies big size (embeds.run (projection big pos role room fit) solve)

theorem cost_random {u v : ℝ} (big : 10 ≤ l) (pos : 0 < A) (role : needed l ≤ k)
    (room : space l A ≤ n-k) (fit : k ≤ n) (solve : solvesRandom n k s b u v) :
    (A:ℝ)^2 * (u-v) ≤ (2:ℝ)^b - 1 + (A:ℝ)^2 * error s b ((4:ℝ)^l)⁻¹ := by
  have h := many_random (hardTrial l big) (by positivity)
    (projection big pos role room fit) solve
  simpa [sq] using h

end Knowing.Packing.Split
