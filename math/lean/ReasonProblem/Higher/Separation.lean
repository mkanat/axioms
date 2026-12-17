import ReasonProblem.Higher.Capacity
import ReasonProblem.Continuum.Suprema

/-! Distinguish every answer sequence by a number. The supremum used
here is the one derived for the readings, before the external comparison. -/
namespace ReasonProblem.Higher
open Continuum Continuum.Order Possibility
noncomputable section

def lowers (p : Replies) : Set Number := Set.range fun i => ((band p i).left : Number)

def valueOf (p : Replies) := sSup (lowers p)

theorem bound (p : Replies) (j : ℕ) :
    ((band p j).right : Number) ∈ upperBounds (lowers p) := by
  rintro _ ⟨i,rfl⟩
  apply Rat.cast_le.mpr
  rcases le_total i j with h|h
  · exact (nested p h).1.trans (ordered p j).le
  exact (ordered p i).le.trans (nested p h).2

theorem digits (p : Replies) (n : ℕ) :
    p n = true ↔ (trial p n : Number) < valueOf p := by
  have inSide : Possibility.inside (band p (n+1)) ((band p n).side half (p n)) :=
    (step_ok (ordered p n) _ _).2.2.1
  have lo : ((band p (n+1)).left : Number) ≤ valueOf p :=
    le_csSup (s := lowers p) ⟨_,bound p n⟩ ⟨n+1,rfl⟩
  have hi : valueOf p ≤ ((band p (n+1)).right : Number) :=
    csSup_le (s := lowers p) (Set.range_nonempty _) (bound p _)
  cases e : p n with
  | false =>
    rw [e] at inSide
    have h : valueOf p < (trial p n : Number) :=
      hi.trans_lt (Rat.cast_lt.mpr inSide.2)
    exact iff_of_false Bool.false_ne_true h.not_gt
  | true =>
    rw [e] at inSide
    exact iff_of_true rfl (lt_of_lt_of_le (Rat.cast_lt.mpr inSide.1) lo)

theorem separated : Function.Injective valueOf := by
  intro p q e
  have aux (i : ℕ) (h : Prefix p q i) : p i = q i := by
    apply Bool.eq_iff_iff.mpr
    rw [digits,digits,trial,trial,same_band h,e]
  have all (n : ℕ) : Prefix p q n := by
    induction n with
    | zero => exact fun _ h => (Nat.not_lt_zero _ h).elim
    | succ n ih =>
      intro i t
      rcases Nat.lt_or_eq_of_le (Nat.le_of_lt_succ t) with k|rfl
      · exact ih i k
      exact aux i ih
  exact funext fun i => aux i (all i)

theorem missed_numbers {S : Type} (f : Fits S) (holds : S → Number → Prop) :
    ∃ P : Number → Prop, ∀ a, ¬∀ x, holds a x ↔ P x := missing f separated holds

theorem missed_functions {S : Type} (f : Fits S) (eval : S → Number → Number) :
    ∃ g : Number → Number, ∀ a, ¬∀ x, eval a x = g x := by
  classical
  obtain ⟨P,k⟩ := missed_numbers f (fun a x => eval a x = 1)
  refine ⟨fun x => if P x then 1 else 0,fun a h => k a (fun x => ?_)⟩
  rw [h x]
  by_cases p : P x <;> simp [p]

end
end ReasonProblem.Higher
