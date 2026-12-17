import Knowing.AdviceAgreement

/-! # Jumping over a finite interval without spoiling earlier tests -/

noncomputable section
namespace Knowing.MarkedOracle
open Finset
open scoped Classical

def leftOver (s : ℕ) : ℝ := 1 / ((s:ℝ) + 1)^4

def slack (r : ℕ) : ℝ := 1 / ((r:ℝ) + 2)

def safe (s r : ℕ) (risk : ℝ) := risk + leftOver s ≤ slack r / 8

theorem positive (s : ℕ) : 0 < leftOver s := by unfold leftOver; positivity

theorem start : safe 8 0 0 := by norm_num [safe,leftOver,slack]

theorem decrease {i : ℕ} (hi : 0 < i) :
    (i:ℝ) / ((i:ℝ)+1)^8 ≤ leftOver (i-1) - leftOver i := by
  have h : 0 < (i:ℝ) := Nat.cast_pos.mpr hi
  unfold leftOver
  rw [Nat.cast_sub hi,Nat.cast_one,sub_add_cancel]
  field_simp
  linarith only [show 0 ≤ (i:ℝ)^7 by positivity, show 0 ≤ (i:ℝ)^6 by positivity,
    show 0 ≤ (i:ℝ)^5 by positivity, show 0 ≤ (i:ℝ)^4 by positivity,
    show 0 ≤ (i:ℝ)^3 by positivity, sq_nonneg (i:ℝ),h]

theorem safe.next {s r : ℕ} {risk risk' : ℝ} (ok : safe s r risk)
    (bound : risk' ≤ risk + (↑(s+1:ℕ):ℝ) / ((↑(s+1:ℕ):ℝ)+1)^8) :
    safe (s+1) r risk' := by
  unfold safe at *
  have h := decrease (Nat.succ_pos s)
  simp only [Nat.succ_eq_add_one,Nat.add_sub_cancel] at h
  linarith only [bound,h,ok]

theorem reserve {s r : ℕ} (lo : 8 ≤ s) (le : r ≤ s) :
    2*((r:ℝ)+2)*leftOver s ≤ slack (r+1) / 8 := by
  have h : (8:ℝ) ≤ s := by exact_mod_cast lo
  have h' : (r:ℝ) ≤ s := by exact_mod_cast le
  unfold leftOver slack
  push_cast
  field_simp
  have prod := mul_le_mul (add_le_add_left h' 2) (add_le_add_left h' 3)
    (by positivity) (by positivity)
  linarith only [prod,show 0 ≤ ((s:ℝ)-8)^4 by positivity,
    pow_nonneg (sub_nonneg.mpr h) 3, sq_nonneg ((s:ℝ)-8),h]

/-- The chance of satisfying the new condition is at least slack r.
An extension which also meets all earlier requirements can still have
little expected cost from the requirements beginning inside the jump. -/
theorem safe.jump {A : Type} [Fintype A] [Nonempty A] {r s u : ℕ}
    (lo : 8 ≤ s) (le : r ≤ s) {risk : ℝ} (ok : safe s r risk)
    (desired failed : Finset A)
    (many : slack r * Fintype.card A ≤ desired.card)
    (few : (failed.card:ℝ) ≤ risk * Fintype.card A)
    (cost : A → ℝ) (nonneg : ∀ x, 0 ≤ cost x)
    (mean : ∑ x, cost x ≤ (leftOver s - leftOver u) * Fintype.card A) :
    ∃ x ∈ desired, x ∉ failed ∧ safe u (r+1) (cost x) := by
  let G := desired \ failed
  have lim : risk ≤ slack r / 2 := by
    unfold safe at ok
    linarith [positive s,show 0 < slack r by unfold slack; positivity]
  have card : slack r / 2 * Fintype.card A ≤ (G.card:ℝ) := by
    have sub : (desired.card:ℝ) ≤ (G.card:ℝ) + failed.card := by
      exact_mod_cast card_le_card_sdiff_add_card (s:=desired) (t:=failed)
    linarith only [sub,many,few,mul_le_mul_of_nonneg_right lim
      (Nat.cast_nonneg (α:=ℝ) (Fintype.card A))]
  have ha : 0 < (Fintype.card A:ℝ) := Nat.cast_pos.mpr Fintype.card_pos
  have hg : G.Nonempty := card_pos.mp (Nat.cast_pos.mp
    (lt_of_lt_of_le (by unfold slack; positivity) card))
  have size : (Fintype.card A:ℝ) ≤ 2*((r:ℝ)+2)*G.card := by
    unfold slack at card
    field_simp at card
    linarith only [card]
  have hmean := (sum_le_sum_of_subset_of_nonneg (subset_univ G) (fun x _ _ => nonneg x)).trans mean
  have left : 0 ≤ leftOver s - leftOver u :=
    nonneg_of_mul_nonneg_left ((sum_nonneg (s:=G) fun x _ => nonneg x).trans hmean) ha
  have bound : ∑ x ∈ G, cost x ≤ ∑ _x ∈ G, 2*((r:ℝ)+2)*(leftOver s - leftOver u) := by
    rw [sum_const,nsmul_eq_mul]
    exact (hmean.trans (mul_le_mul_of_nonneg_left size left)).trans_eq (by ring)
  obtain ⟨x,hx,hsmall⟩ := exists_le_of_sum_le hg bound
  obtain ⟨h1,h2⟩ := mem_sdiff.mp hx
  refine ⟨x,h1,h2,?_⟩
  unfold safe
  linarith only [hsmall,reserve lo le, positive u,
    mul_nonneg (Nat.cast_nonneg (α:=ℝ) r) (positive u).le]

end Knowing.MarkedOracle
