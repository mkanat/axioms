import Mathlib.Algebra.Polynomial.Roots
import Mathlib.Data.Fintype.Pigeonhole
import Mathlib.Data.Fintype.BigOperators
import Mathlib.Tactic.Ring

/-! # Specializing a polynomial relation at a point outside its sample set -/

noncomputable section
namespace Knowing.CoreGap
open Finset
open scoped Classical

open Polynomial
variable {L : Type} [Field L] {J b d : ℕ} {S : Finset L} {u : L}

def Low (b : ℕ) (f : L → L) :=
  ∃ p : L[X], p.natDegree ≤ b ∧ ∀ x, p.eval x = f x

theorem fixed (c : L) : Low 0 (fun _ => c) :=
  ⟨C c,by simp,fun _ => by simp⟩

theorem shift (u : L) (j : ℕ) : Low j (fun x => (x-u)^j) :=
  ⟨(X-C u)^j,by simp,fun _ => by simp⟩

theorem Low.raise {f : L → L} (lo : Low b f) (le : b ≤ d) : Low d f := by
  obtain ⟨p,h,e⟩ := lo
  exact ⟨p,h.trans le,e⟩

theorem Low.mul {f g : L → L} (l : Low b f) (m : Low d g) :
    Low (b+d) (fun x => f x * g x) := by
  obtain ⟨p,h,e⟩ := l
  obtain ⟨q,k,w⟩ := m
  exact ⟨p*q,natDegree_mul_le.trans (Nat.add_le_add h k),fun x => by rw [eval_mul,e,w]⟩

theorem Low.scale {f : L → L} (l : Low b f) (c : L) :
    Low b (fun x => c * f x) := by
  simpa only [zero_add] using (fixed c).mul l

theorem low_sum {I : Type} [Fintype I] {f : I → L → L} (h : ∀ i, Low b (f i)) :
    Low b (fun x => ∑ i, f i x) := by
  choose p deg value using h
  refine ⟨∑ i, p i,?_,?_⟩
  · apply natDegree_sum_le_of_forall_le
    exact fun i _ => deg i
  intro x
  simp only [eval_finsetSum,value]

theorem Low.zero {f : L → L} (h : Low b f) (many : b < S.card)
    (vanish : ∀ x ∈ S, f x = 0) (u : L) : f u = 0 := by
  obtain ⟨p,deg,atX⟩ := h
  have eq := eq_zero_of_natDegree_lt_card_of_eval_eq_zero' p S
    (fun x hx => (atX x).trans (vanish x hx)) (deg.trans_lt many)
  rw [← atX,eq,eval_zero]

/-- Factor off the first i powers before specializing. The sample
points all differ from u, so division does not lose a single sample. -/
theorem specialize {f : Fin J → L → L} (i : Fin J)
    (outside : u ∉ S) (many : J + b ≤ S.card) (low : ∀ j, Low b (f j))
    (before : ∀ j, j < i → ∀ x, f j x = 0)
    (vanish : ∀ x ∈ S, ∑ j, (x-u)^j.val * f j x = 0) : f i u = 0 := by
  let g (j : Fin J) (x : L) := (x-u)^(j.val-i.val) * f j x
  have degree : Low (J-1+b) (fun x => ∑ j, g j x) := by
    apply low_sum (f := g)
    intro j
    exact ((shift u (j.val-i.val)).mul (low j)).raise (by omega)
  have zeros : ∀ x ∈ S, ∑ j, g j x = 0 := by
    intro x hx
    have nz : (x-u)^i.val ≠ 0 := pow_ne_zero _
      (sub_ne_zero.mpr (fun h => outside (h ▸ hx)))
    apply (mul_eq_zero.mp (show (x-u)^i.val * (∑ j, g j x) = 0 from ?_)).resolve_left nz
    rw [mul_sum,← vanish x hx]
    apply sum_congr rfl
    intro j _
    by_cases h : j < i
    · simp [g,before _ h]
    have le : i.val ≤ j.val := not_lt.mp h
    unfold g
    rw [← mul_assoc,← pow_add,Nat.add_sub_of_le le]
  have eq := degree.zero (S := S) (by have := i.isLt; omega) zeros u
  rw [sum_eq_single i] at eq
  · simpa [g] using eq
  · intro j _ ne
    rcases lt_or_gt_of_ne ne with h|h
    · simp [g,before _ h]
    · simp [g,zero_pow (show j.val-i.val ≠ 0 by omega)]
  · simp

end Knowing.CoreGap
