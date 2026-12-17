import Knowing.AddressErrors

/-! # Quadratic total response to a single hidden mark with quantum advice -/

noncomputable section
namespace Knowing.MarkedOracle
open Finset
open scoped Classical

namespace Look
open SparseQueries Hybrid

variable {J W : Type} [Fintype J] [Fintype W] {n : ℕ} {g : ℕ → Gate J}
    {x : W → ℕ → J → Bool} {f : ℕ → J → Bool} {u v a h : W → ℕ → J → ℝ} {D : ℝ}


def change (a u v : W → ℕ → J → ℝ) (w : W) (t : ℕ) :=
  dot (a w t) (u w t) - dot (a w t) (v w t)

theorem step (run : ∀ w, Forward n g (x w) f (u w) (v w))
    (back : ∀ w, Backward n g f (a w) (h w)) (cost : Paid x f v n D)
    (rev : Paid x f h n D) (pos : 0 ≤ D) (t : ℕ) (lt : t < n) :
    ∑ w, |change a u v w (t+1) - change a u v w t| ≤ 2*D + 4*t*D := by
  have each (w) : |change a u v w (t+1) - change a u v w t| ≤
      missed (x w t) (f t) (v w t) + missed (x w t) (f t) (h w t) +
        gap (phase (x w t) (h w t)) (phase (f t) (h w t)) * gap (u w t) (v w t) := by
    have e := step_identity (run w) (back w) f t lt
    simp only [repair,sub_self,sub_zero] at e
    unfold change
    rw [e]
    exact (abs_add_le _ _).trans (add_le_add
      (missing_linear _ _ _ _ _ _ (fun _ ne => ⟨ne,ne⟩)) (dot_mixed ..))
  apply (sum_le_sum (s:=univ) fun w _ => each w).trans
  rw [sum_add_distrib,sum_add_distrib]
  exact add_le_add ((add_le_add (cost t lt) (rev t lt)).trans_eq (two_mul D).symm)
    (cross run cost rev pos t lt)

theorem amplitude (run : ∀ w, Forward n g (x w) f (u w) (v w))
    (back : ∀ w, Backward n g f (a w) (h w)) (cost : Paid x f v n D)
    (rev : Paid x f h n D) (pos : 0 ≤ D) :
    ∑ w, |change a u v w n| ≤ 2*(n:ℝ)^2*D := by
  have bound (t : ℕ) (le : t ≤ n) : ∑ w, |change a u v w t| ≤ 2*(t:ℝ)^2*D := by
    induction t with
    | zero =>
      have start (w : W) := (run w).start
      simp [change,start]
    | succ t ih =>
      have split (w : W) : |change a u v w (t+1)| ≤
          |change a u v w (t+1) - change a u v w t| + |change a u v w t| := by
        simpa only [sub_add_cancel] using
          abs_add_le (change a u v w (t+1) - change a u v w t) (change a u v w t)
      apply (sum_le_sum (s:=univ) fun w _ => split w).trans
      rw [sum_add_distrib]
      exact (add_le_add (step run back cost rev pos t le)
        (ih (Nat.le_of_succ_le le))).trans_eq (by push_cast; ring)
  exact bound n le_rfl

/-- Apply to the reflected computation with 2q queries. The two sweeps
with the row empty may start from a different vector for every w. -/
theorem probability {q : ℕ} {p p₀ : W → ℝ}
    (run : ∀ w, Forward (2*q) g (x w) f (u w) (v w))
    (back : ∀ w, Backward (2*q) g f (a w) (h w)) (cost : Paid x f v (2*q) D)
    (rev : Paid x f h (2*q) D) (pos : 0 ≤ D)
    (folded : ∀ w, change a u v w (2*q) = -2 * (p w - p₀ w)) :
    ∑ w, |p w - p₀ w| ≤ 4*(q:ℝ)^2*D := by
  have all := amplitude run back cost rev pos
  simp_rw [folded,abs_mul,abs_neg,abs_of_pos (by norm_num : (0:ℝ)<2)] at all
  rw [←mul_sum] at all
  push_cast at all
  linarith only [all]

end Look

end Knowing.MarkedOracle
