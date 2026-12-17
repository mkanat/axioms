import ReasonProblem.Freedom.Windows
import ReasonProblem.Possibility.Intervals

/-! The predicate and the supremum are used only in the proof that
one parameter meets all requirements. No selection is made by a run. -/
namespace ReasonProblem.Freedom
open Possibility
noncomputable section

def segment (u : Span) (p : Replies) : ℕ → Span
  | 0 => u
  | i+1 => child (segment u p i) (p i)

variable {u : Span} (h : Live u) (p : Replies)
include h

theorem live (i : ℕ) : Live (segment u p i) := by
  induction i with
  | zero => exact h
  | succ i ih => exact (next ih _).1

theorem inward (i : ℕ) : Narrow (segment u p (i+1)) (segment u p i) :=
  (next (live h p i) (p i)).2.2

theorem compatible (i j : ℕ) : (segment u p i).left ≤ (segment u p j).right := by
  rcases le_total i j with a|a
  · have inc : Monotone fun n => (segment u p n).left :=
      monotone_nat_of_le_succ fun n => (inward h p n).1.le
    exact (inc a).trans (le_of_lt (live h p j))
  have dec : Antitone fun n => (segment u p n).right :=
    antitone_nat_of_succ_le fun n => (inward h p n).2.le
  exact (le_of_lt (live h p i)).trans (dec a)

theorem realize : ∃ r : ℝ, ∀ i, In (segment u p i) r := by
  let L := Set.range fun n => (segment u p n).left
  have g (j : ℕ) : (segment u p j).right ∈ upperBounds L := by
    rintro _ ⟨i,rfl⟩
    exact compatible h p i j
  have b : BddAbove L := ⟨_,g 0⟩
  refine ⟨sSup L,fun i => ?_⟩
  have e := inward h p i
  exact ⟨e.1.trans_le (le_csSup b (Set.mem_range_self _)),
    (csSup_le (Set.range_nonempty _) (g (i+1))).trans_lt e.2⟩

end
end ReasonProblem.Freedom
