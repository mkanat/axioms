import ReasonProblem.Current
import ReasonProblem.Collapse

/-! Optional translation of membership diagrams into numerals on one stock. -/
namespace ReasonProblem.HF
open ReasonSpace ReasonSpace.Paper Current

theorem diagram {I : Type} {V : Type*} {a b : I} (ab : a ≠ b) (kids : V → Finset V)
    (wf : WellFounded (fun u v => u ∈ kids v)) (dist : Function.Injective kids) :
    ∃ name : V → Count,
      (∀ v, Numerals.Formed (weights (useAt a b (name v)))) ∧
      Function.Injective (fun v => weights (useAt a b (name v))) ∧
      (∀ x y, Mem (standard (name x)) (standard (name y)) ↔ x ∈ kids y) := by
  obtain ⟨f, ok, _⟩ := collapse kids wf
  have inj := (faithful kids wf ok).mpr dist
  let name := fun v => standard.symm (f v)
  have val (v : V) : standard (name v) = f v := standard.apply_symm_apply _
  refine ⟨name, fun v => present a b ab _, ?_, ?_⟩
  · intro x y e
    exact inj (standard.symm.injective ((exact_names a b ab _ _).mp e))
  · intro x y
    rw [val, val]
    exact embeds kids ok inj x y

end ReasonProblem.HF
