import Knowing.TileSize
import Knowing.TableRows

/-! # A finite size–negation bound for ordinary CLIQUE -/

noncomputable section
namespace Knowing.Packing
open Finset Inversions
open scoped Classical

open Cslib.Circuits.Monotone.RealWPluck Fintype

variable {n k s b l r L B J A : ℕ}

def width (l r : ℕ) := r + hrBits 2 l

def overhead (l r L J B : ℕ) :=
  2^r * (span (width l r))^2 * hrQ 2 l +
    L*J*((hrQ 2 l)^B * (hrQ 2 l)^B)

abbrev Hard (l : ℕ) := harnikRazFn 2 (hrN 2 l)

def fitsCopies (n k l : ℕ) (I : Type) :=
  embeds n k (bundle I (bits (hrN 2 l))) (copies I (Hard l))

theorem pack (posA : 0 < A) (big : 10 ≤ l) (fit : k ≤ n)
    (rows : hrCol 2 l ≤ 2^r) (coef : hrD 2 l ≤ L*B) (batch : 2^r ≤ J*B)
    (roles : 3*2^r + L*J ≤ k)
    (room : 2*A*span (width l r) + overhead l r L J B ≤ n-k) :
    fitsCopies n k l (Blocks (width l r) (Fin A)) := by
  let : Fintype (Alphabet l) := Fintype.ofEquiv _ (letter l)
  have ca : card (Alphabet l) = hrQ 2 l := by
    rw [← card_congr (letter l),Fintype.card_fin]
  let e : Alphabet l ≃ Color (hrBits 2 l) := Fintype.equivOfCardEq (by rw [ca,colors]; rfl)
  obtain ⟨row⟩ := Function.Embedding.nonempty_of_card_le
    (show card (Column l) ≤ card (Color r) by rw [colors,Fintype.card_fin]; exact rows)
  obtain ⟨block⟩ := Function.Embedding.nonempty_of_card_le
    (show card (Fin (hrD 2 l)) ≤ card (Fin L × Fin B) by simpa using coef)
  obtain ⟨pos⟩ := Function.Embedding.nonempty_of_card_le
    (show card (Color r) ≤ card (Fin J × Fin B) by simpa [colors] using batch)
  have posL : 0 < L := by
    by_contra! h
    simp [hrD,Nat.eq_zero_of_le_zero h] at coef
    omega
  have posJ : 0 < J := by
    by_contra! h
    simp [Nat.eq_zero_of_le_zero h] at batch
  let check := polynomial pos block (sample row)
  have h := reduce (splitSlots r e) check (question row) (question_bit row) posA
    (by simpa only [Place,card_prod,Fintype.card_fin,colors] using roles)
    (by
      simp only [Place,GridLabel,Label,card_prod,Fintype.card_fin,ZMod.card,card_fun,ca]
      unfold overhead width at room
      omega)
    fit
  unfold check at h
  rw [table_eq row pos block big posL posJ] at h
  exact h

/-- A size s circuit with b negations for k-clique on n vertices. There
are no hypotheses on the circuit other than correctness on simple graphs
and the listed numerical inequalities. -/
theorem clique_cost
    (solve : solves n k s b) (big : 10 ≤ l) (fit : k ≤ n)
    (rows : hrCol 2 l ≤ 2^r) (coef : hrD 2 l ≤ L*B) (batch : 2^r ≤ J*B)
    (roles : 3*2^r + L*J ≤ k)
    (room : 2*A*span (width l r) + overhead l r L J B ≤ n-k)
    (enough : 4 * 2^(width l r) * 2^b ≤ (A * span (width l r))^2) :
    4^l ≤ 2*s := by
  have posA : 0 < A := by
    by_contra! h
    simp [Nat.eq_zero_of_le_zero h] at enough
  have h := pack posA big fit rows coef batch roles room
  exact cost_copies big (block_count enough) (embeds.run h solve)

end Knowing.Packing
