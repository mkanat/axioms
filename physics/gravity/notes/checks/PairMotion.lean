import RelationalTime.Models.Clock
import Mathlib.Tactic.Linarith

/-! A single tie tests equality of the positions of any two participants.
The Observer uses terms and answers only. All coordinates are in the proof. -/

set_option autoImplicit false
noncomputable section

namespace PairMotion
open ReasonSpace ReasonSpace.Paper Term

variable {I : Type} [Fintype I]
variable {V : Type*} [NormedAddCommGroup V] [InnerProductSpace ℝ V]

/-- The common padding refers to each existing label at least once. -/
theorem padding [Nonempty I] : ∃ z : Term I, Full (weights z) := by
  obtain ⟨p, h⟩ := exists_full (I := I)
  obtain ⟨z, rfl⟩ := h.1.finite
  exact ⟨z, h⟩

/-- If the two participants are identical, ask nothing. Otherwise compare
the second with their Collection at the first, after common padding. -/
def same (r : Answers I) (z a b : Term I) : Prop :=
  Regroup a b ∨ (¬ Regroup a b ∧ RelationalTime.Clock.tie r
    (joint z a) (joint z b) (joint (joint z a) (joint z b)))

variable {z a b : Term I}

lemma legal (enough : 3 ≤ Fintype.card I) (all : Full (weights z)) (ne : ¬ Regroup a b) :
    Ask (weights (joint z a)) (weights (joint z b))
      (weights (joint (joint z a) (joint z b))) := by
  have diff : weights (joint z a) ≠ weights (joint z b) := by
    intro e
    apply ne
    rw [Regroup.iff_weights]
    simp only [weights_joint, pair] at e
    exact add_left_cancel (smul_right_injective (W I) (by norm_num : (2:ℝ)⁻¹ ≠ 0) e)
  have full : Full (weights (joint z a)) := all.left (valid_weights a)
  exact full.ask enough (valid_weights _) (valid_weights _) diff
    (left_ne diff).symm (right_ne diff).symm

variable {s : Laws I} {p : I → V}

theorem same_iff (h : RepresentsAll p s) (enough : 3 ≤ Fintype.card I)
    (all : Full (weights z)) (a b : Term I) :
    same s.answers z a b ↔ mark p (weights a) = mark p (weights b) := by
  by_cases e : Regroup a b
  · exact iff_of_true (.inl e) (congrArg (mark p) (Regroup.iff_weights.mp e))
  rw [same, or_iff_right e, and_iff_right e]
  change s.tie (weights (joint z a)) (weights (joint z b))
    (weights (joint (joint z a) (joint z b))) ↔ _
  rw [h.tie (legal enough all e)]
  simp only [weights_joint, mark_pair, dist_left_mid]
  have zero (r : ℝ) : r = r/2 ↔ r = 0 := by constructor <;> intro <;> linarith
  rw [zero, dist_eq_zero]
  simp only [midpoint_eq_smul_add, invOf_eq_inv]
  exact (smul_right_injective V (by norm_num : (2:ℝ)⁻¹ ≠ 0)).eq_iff.trans
    (add_left_cancel_iff)

def coast (r : Answers I) (z old now next : Term I) := same r z (joint old next) now

/-- A pair's previous and next Collections have its current Collection
as their midpoint, exactly when the members change steps oppositely. -/
theorem pair_coasts (h : RepresentsAll p s) (enough : 3 ≤ Fintype.card I)
    (all : Full (weights z)) (a b c d e f : Term I) :
    coast s.answers z (joint a b) (joint c d) (joint e f) ↔
    ((mark p (weights e) - mark p (weights c)) -
      (mark p (weights c) - mark p (weights a))) =
      -((mark p (weights f) - mark p (weights d)) -
        (mark p (weights d) - mark p (weights b))) := by
  rw [coast, same_iff h enough all]
  simp only [weights_joint, mark_pair, midpoint_eq_smul_add, invOf_eq_inv]
  have compare (a b c d : V) (link : (4:ℝ) • (a-b) = c-d) : a = b ↔ c = d := by
    rw [← sub_eq_zero, ← sub_eq_zero (a := c), ← link, smul_eq_zero,
      or_iff_right (by norm_num : (4:ℝ) ≠ 0)]
  exact compare _ _ _ _ (by module)

/-- Both questions can have the newest clock mark t as their subject. -/
def atPresent (r : Answers I) (t : I) (z a b : Term I) : Prop :=
  Regroup a b ∨ (¬ Regroup a b ∧
    RelationalTime.Clock.tie r (point t) (joint z a) (joint z b) ∧
    RelationalTime.Clock.tie r (point t) (joint z a) (joint (joint z a) (joint z b)))

lemma full_ask_at {x y : W I} (enough : 3 ≤ Fintype.card I)
    (hx : Full x) (hy : Full y) (diff : x ≠ y) (t : I) : Ask (atom t) x y := by
  classical
  have lt : ({t} : Finset I).card < (Finset.univ : Finset I).card := by
    rw [Finset.card_singleton, Finset.card_univ]
    omega
  obtain ⟨k, _, hk⟩ := Finset.exists_mem_notMem_of_card_lt_card lt
  have ne : t ≠ k := Ne.symm (mt Finset.mem_singleton.mpr hk)
  exact (hx.ask enough hy.toValid (atom_valid t) diff
    (apart t ne (hx.pos k)).symm (apart t ne (hy.pos k)).symm).turn.turn

lemma two_ties (t x y : V) :
    (dist t x = dist t y ∧ dist t x = dist t (midpoint ℝ x y)) ↔ x = y := by
  constructor
  · rintro ⟨h, g⟩
    have eq := median x y t
    rw [dist_comm _ t, dist_comm x t, dist_comm y t, ← g, ← h] at eq
    exact dist_eq_zero.mp (by nlinarith)
  · rintro rfl
    simp

theorem atPresent_iff (h : RepresentsAll p s) (enough : 3 ≤ Fintype.card I)
    (all : Full (weights z)) (t : I) (a b : Term I) :
    atPresent s.answers t z a b ↔ same s.answers z a b := by
  by_cases e : Regroup a b
  · exact iff_of_true (.inl e) (.inl e)
  have q := legal enough all e
  have x : Full (weights (joint z a)) := all.left (valid_weights _)
  have y : Full (weights (joint z b)) := all.left (valid_weights _)
  have m : Full (weights (joint (joint z a) (joint z b))) := x.left y.toValid
  rw [atPresent, or_iff_right e, and_iff_right e, same_iff h enough all]
  change s.tie (atom t) (weights (joint z a)) (weights (joint z b)) ∧
    s.tie (atom t) (weights (joint z a)) (weights (joint (joint z a) (joint z b))) ↔ _
  rw [h.tie (full_ask_at enough x y q.px t), h.tie (full_ask_at enough x m q.py t)]
  simp only [weights_joint, mark_pair]
  rw [two_ties]
  simp only [midpoint_eq_smul_add, invOf_eq_inv]
  exact (smul_right_injective V (by norm_num : (2:ℝ)⁻¹ ≠ 0)).eq_iff.trans add_left_cancel_iff

end PairMotion
