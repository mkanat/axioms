import Knowing.PublicBatches

/-! # One public random string for all requests at a size -/

noncomputable section
namespace Knowing.PublicFilter
open Finset
open scoped Classical

open Knowing.Advice

variable {Ω L Q : Type} [Fintype Ω] [Fintype L] [Nonempty L]

/-- A successful draw can have many possible labels. At least one fixed
label will keep an inverse-polynomial chance of success. -/
theorem frequent (P : L → Ω → Prop) (a : ℕ)
    (hit : Fintype.card Ω ≤ a * count (fun w => ∃ l, P l w)) :
    ∃ l, Fintype.card Ω ≤ a * Fintype.card L * count (P l) := by
  obtain ⟨l,_,hi⟩ := univ.exists_max_image (fun j => count (P j)) univ_nonempty
  have t := count_union (fun w j => P j w)
  have bound := t.trans (sum_le_card_nsmul _ _ _ hi)
  rw [card_univ,Nat.nsmul_eq_mul] at bound
  exact ⟨l,by rw [mul_assoc];exact hit.trans (Nat.mul_le_mul_left _ bound)⟩

variable [Fintype Q] {a n : ℕ}

abbrev Tape (Ω : Type) (k n : ℕ) := Fin (2*n) → Fin (k*4) → Ω

def reply (P : Q → L → Ω → Prop) (k n : ℕ) (q : Q) (l : L) :=
  many (anyHit (P q l) (k*4)) n

/-- Assign each request one type of obligation. A nonempty request with
several allowed answers can be excluded from Q. -/
theorem simultaneous (P : Q → L → Ω → Prop) (kind : Q → Option L)
    (pos : 0 < a) (size : 16*Fintype.card Q ≤ 2^(2*n))
    (empty : ∀ q, kind q = none → Fintype.card Ω ≤ a * count (fun w => ∃ l, P q l w))
    (single : ∀ q l, kind q = some l →
      16*(a*Fintype.card L*4)*count (P q l) ≤ Fintype.card Ω) :
    16*count (fun w : Tape Ω (a*Fintype.card L) n => ∃ q,
      match kind q with
      | none => ¬∃ l, reply P (a*Fintype.card L) n q l w
      | some l => reply P (a*Fintype.card L) n q l w) ≤
      Fintype.card (Tape Ω (a*Fintype.card L) n) := by
  apply adaptive _ _ size
  intro q
  cases eq : kind q with
  | none =>
    obtain ⟨l,good⟩ := frequent (P q) a (empty q eq)
    have miss := many_misses _ (Nat.mul_pos pos Fintype.card_pos) good
    refine le_trans (Nat.mul_le_mul_left _ (count_mono ?_)) (half_common _ miss n)
    exact fun w h pass => h ⟨l,pass⟩
  | some l =>
    exact half_rare _ (any_hit_upper (P q l) _ (single q l eq)) n

end Knowing.PublicFilter
