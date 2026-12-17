import ReasonProblem.Continuum.Arithmetic

/-! The complete linear order on readings. The conventional empty and
unbounded cases get a default value, outside the least bound theorem. -/
namespace ReasonProblem.Continuum
open Continuum.Order
open scoped Pointwise
noncomputable section

theorem reads_lt (x : Number) (q : ℚ) : below x q ↔ (q : Number) < x := by
  obtain ⟨u,rfl⟩ := all_values x
  rw [seq_below,cast,← fixed,strict]

instance archimedean : Archimedean Number := by
  apply archimedean_iff_rat_le.mpr
  intro x
  obtain ⟨p,h⟩ := x.ok.rejects
  exact ⟨val p,le_of_not_gt fun e => h ((spellings _ _).mp ((reads_lt _ _).mpr e))⟩

def combined (s : Set Number) (h : s.Nonempty ∧ BddAbove s) : Number :=
  ⟨any (fun i : s => i.val),by
    obtain ⟨⟨x,hx⟩,⟨u,hu⟩⟩ := h
    exact valid _ ⟨x,hx⟩ (u := u) (fun i => hu i.property)⟩

open Classical in
def ceiling (s : Set Number) := if h : s.Nonempty ∧ BddAbove s then combined s h else 0

theorem ceiling_spec (s : Set Number) (ne : s.Nonempty) (bd : BddAbove s) :
    IsLUB s (ceiling s) := by
  rw [ceiling,dite_eq_left ⟨ne,bd⟩]
  exact ⟨fun x hx _ t => ⟨⟨x,hx⟩,t⟩,fun _ k p ⟨i,h⟩ => k i.property p h⟩

instance complete_order : ConditionallyCompleteLinearOrder Number where
  __ := linear
  __ := LinearOrder.toLattice
  sSup := ceiling
  sInf s := -ceiling (-s)
  isLUB_csSup := ceiling_spec
  isGLB_csInf s ne bd := by
    obtain ⟨x,hx⟩ := ne
    exact isLUB_neg.mp (ceiling_spec (-s) ⟨-x,by simpa using hx⟩ (bddAbove_neg.mpr bd))
  csSup_of_not_bddAbove s h := by
    simp [ceiling,h]
  csInf_of_not_bddBelow s h := by
    simp [ceiling,bddAbove_neg,h]

theorem union (s : Set Number) (ne : s.Nonempty) (bd : BddAbove s) (p : Request) :
    (sSup s).yes p ↔ ∃ x ∈ s, x.yes p := by
  change (ceiling s).yes p ↔ _
  rw [ceiling,dite_eq_left ⟨ne,bd⟩]
  exact ⟨fun ⟨x,h⟩ => ⟨_,x.property,h⟩,fun ⟨x,h,t⟩ => ⟨⟨x,h⟩,t⟩⟩

end
end ReasonProblem.Continuum
