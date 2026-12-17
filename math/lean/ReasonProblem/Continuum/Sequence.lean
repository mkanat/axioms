import ReasonProblem.Continuum.Rational
import Mathlib.Algebra.Order.CauSeq.Completion

/-! Rational sequences for arithmetic. All bounds and all separation
arguments in this module are over the rationals. -/
namespace ReasonProblem.Continuum
open Continuum.Order
abbrev Seq := CauSeq ℚ abs

def steady (q : ℚ) : Seq := CauSeq.const abs q

theorem between {u v : Seq} (h : u < v) : ∃ q : ℚ, u < steady q ∧ steady q < v := by
  obtain ⟨e,he,i,a⟩ := h
  obtain ⟨j,b⟩ := u.cauchy₂ (show 0 < e/4 by linarith)
  let m := max i j
  have near (n : ℕ) (hn : m ≤ n) : |u n - u m| < e/4 :=
    b n (le_trans (le_max_right i j) hn) m (le_max_right _ _)
  refine ⟨u m + e/2,⟨e/4,by linarith,m,fun n hn => ?_⟩,
    e/4,by linarith,m,fun n hn => ?_⟩
  · change e/4 ≤ u m + e/2 - u n
    linarith [(abs_lt.mp (near n hn)).2]
  change e/4 ≤ v n - (u m + e/2)
  have gap : e ≤ v n - u n := a n (le_trans (le_max_left i j) hn)
  linarith [(abs_lt.mp (near n hn)).1]

def ofSeq (u : Seq) : Number where
  yes p := steady (val p) < u
  ok := {
    accepts := by
      obtain ⟨q,h⟩ := u.exists_lt
      exact ⟨ask q,by rw [read_back]; exact h⟩
    rejects := by
      obtain ⟨q,h⟩ := u.exists_gt
      exact ⟨ask q,by rw [read_back]; exact h.not_gt⟩
    lower := fun p q t a => lt_trans (CauSeq.const_lt.mpr ((cross p q).mp t)) a
    further := by
      intro p h
      obtain ⟨q,a,b⟩ := between h
      exact ⟨ask q,(cross _ _).mpr (by rw [read_back]; exact CauSeq.const_lt.mp a),
        by rwa [read_back]⟩ }

theorem seq_below (u : Seq) (q : ℚ) : below (ofSeq u) q ↔ steady q < u := by
  change steady (val (ask q)) < u ↔ _
  rw [read_back]

theorem fixed (q : ℚ) : ofSeq (steady q) = rat q := same (fun _ => CauSeq.const_lt)

theorem seq_order {u v : Seq} : incl (ofSeq u) (ofSeq v) ↔ u ≤ v := by
  refine ⟨fun h => ?_,fun h _ e => lt_of_lt_of_le e h⟩
  refine (CauSeq.le_total u v).elim id fun k => ?_
  rcases k with t | t
  · obtain ⟨q,a,b⟩ := between t
    exact (a.not_gt ((seq_below v q).mp (h _ ((seq_below u q).mpr b)))).elim
  exact Or.inr (Setoid.symm t)

theorem same_seq {u v : Seq} : ofSeq u = ofSeq v ↔ u ≈ v := by
  constructor
  · intro h
    exact CauSeq.le_antisymm (seq_order.mp (by rw [h]; exact fun _ e => e))
      (seq_order.mp (by rw [h]; exact fun _ e => e))
  intro h
  exact same fun p =>
    ⟨fun e => CauSeq.lt_of_lt_of_eq e h,fun e => CauSeq.lt_of_lt_of_eq e (Setoid.symm h)⟩

end ReasonProblem.Continuum
