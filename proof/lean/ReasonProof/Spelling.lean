import ReasonProblem.Logic.Finished
import ReasonProblem.NumeralQuestion

/-!
Minimum nesting depth of a trial in §13. This concerns all spellings of
the participant. It is independent of the decision reached in a drawing.
-/
namespace ReasonProof.Spelling
open ReasonSpace ReasonSpace.Paper ReasonProblem ReasonProblem.Numerals
namespace Writing
variable {I : Type}

def depth : Term I → ℕ
  | .point _ => 0
  | .joint t u => max (depth t) (depth u) + 1

theorem half (n : ℕ) : share (n+1) = share n / 2 := by
  simp [share, pow_succ, div_eq_mul_inv]

theorem decreases {n m : ℕ} (h : n ≤ m) : share m ≤ share n :=
  pow_le_pow_of_le_one (by norm_num) (by norm_num) h

theorem positive (n : ℕ) : 0 < share n := by unfold share; positivity

/-- A label with a positive contribution must supply at least one leaf
of the full binary tree at this depth. The proof works on the writing. -/
theorem minimum_share (i : I) : ∀ t : Term I, Structural.Descriptions.Written t →
    weights t i = 0 ∨ share (depth t) ≤ weights t i := by
  classical
  apply Structural.Descriptions.written_induction
  · intro j
    change atom j i = 0 ∨ share 0 ≤ atom j i
    by_cases h : j = i <;> simp [h, share]
  intro t u a b
  change pair (weights t) (weights u) i = 0 ∨
    share (max (depth t) (depth u) + 1) ≤ pair (weights t) (weights u) i
  rw [pair_apply, half]
  have l := decreases (le_max_left (depth t) (depth u))
  have r := decreases (le_max_right (depth t) (depth u))
  have p := positive (max (depth t) (depth u))
  rcases a with x|x <;> rcases b with y|y
  · exact .inl (by rw [x, y]; norm_num)
  all_goals exact .inr (by linarith)

theorem value (a b : I) (n : ℕ) :
    weights (trial b a n) = mix (atom a) (atom b) n := by
  induction n with
  | zero => exact (mix_zero _ _).symm
  | succ n ih =>
    change pair (atom b) (weights (trial b a n)) = _
    rw [ih, mix_succ, pair_comm]

theorem contribution (a b : I) (ab : a ≠ b) (n : ℕ) :
    weights (trial b a n) a = share n := by
  classical
  rw [value]
  simp [mix, ab.symm]

theorem attained (a b : I) (ab : a ≠ b) (n : ℕ) :
    Structural.Descriptions.Made (trial b a n) ∧ depth (trial b a n) = n := by
  classical
  induction n with
  | zero => exact ⟨Structural.Descriptions.make_label a, rfl⟩
  | succ n h =>
    refine ⟨Structural.Descriptions.make_pair (Structural.Descriptions.make_label b) h.1 ?_, ?_⟩
    · intro e
      have same := congrFun ((Regroup.iff_weights _ _).mp e) a
      change atom b a = weights (trial b a n) a at same
      rw [contribution a b ab] at same
      exact (positive n).ne (by simpa [ab.symm] using same)
    change max 0 (depth (trial b a n)) + 1 = _
    simp [h.2]

theorem minimum_depth (a b : I) (ab : a ≠ b) (n : ℕ) {t : Term I}
    (written : Structural.Descriptions.Written t)
    (e : weights t = mix (atom a) (atom b) n) : n ≤ depth t := by
  have exactShare := minimum_share a t written
  rw [e, ← value, contribution a b ab] at exactShare
  have f := exactShare.resolve_left (positive n).ne'
  by_contra! small
  have u := decreases (show depth t + 1 ≤ n from small)
  rw [half] at u
  linarith [positive (depth t)]

theorem regrouping (a b : I) (ab : a ≠ b) (n : ℕ) {t : Term I}
    (written : Structural.Descriptions.Written t) (e : Regroup t (trial b a n)) :
    n ≤ depth t :=
  minimum_depth a b ab n written (((Regroup.iff_weights _ _).mp e).trans (value a b n))

end Writing
end ReasonProof.Spelling
