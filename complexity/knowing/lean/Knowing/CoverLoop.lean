import Knowing.HitLists

/-! # An iterative implementation of the halving cover -/

noncomputable section
namespace Knowing.Hash
open Finset
open scoped Classical

variable {k r : ℕ} (t : Bits k)

abbrev Record (r : ℕ) := {Q : Groups k // Valid r t Q} × Finset (Fiber k r)

def advance (u : Record t r) : Record t r :=
  if ne : u.1.val.Nonempty then
    let b := pick t u.1.val ne u.1.property
    (⟨remaining t u.1.val b,valid_remaining _ _ u.1.property b⟩,insert b u.2)
  else u

theorem advance_sub (u : Record t r) : (advance t u).1.val ⊆ u.1.val := by
  unfold advance
  split
  · exact filter_subset _ _
  exact Subset.rfl

theorem sweep (d : ℕ) (u : Record t r) :
    let v := (advance t)^[d] u
    v.1.val ⊆ u.1.val ∧ v.2 = u.2 ∪ cover t d u.1.val u.1.property := by
  induction d generalizing u with
  | zero => simp [cover]
  | succ d ih =>
    rw [Function.iterate_succ_apply]
    obtain ⟨sub,out⟩ := ih (advance t u)
    refine ⟨sub.trans (advance_sub _ _),?_⟩
    rw [out,cover]
    by_cases ne : u.1.val.Nonempty
    · rw [dite_eq_left ne,advance,dite_eq_left ne]
      ext
      simp [or_left_comm]
    have old : cover t d u.1.val u.1.property = ∅ := by
      cases d <;> simp [cover,ne]
    rw [dite_eq_right ne,advance,dite_eq_right ne,old]

end Knowing.Hash
