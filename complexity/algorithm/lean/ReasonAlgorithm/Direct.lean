import ReasonComputation.Universal

/-! Fix a procedure for f itself. Only the argument varies at run time.
This proof uses the earlier compiler, without a universal evaluator. -/
noncomputable section
namespace ReasonAlgorithm
open ReasonComputation Turing Turing.PartrecToTM2 StateTransition

def initial (c : Program) (n : ℕ) := showRow c (init c [n])

theorem direct {f : ℕ →. ℕ} (hf : Partrec f) :
    ∃ c : Program, ∀ n y, Result (compile c) (initial c n) y ↔
      ∃ m ∈ f n, output c m = y := by
  obtain ⟨c,h⟩ := ToPartrec.Code.exists_code (Nat.Partrec'.part_iff₁.mpr hf)
  refine ⟨c,fun n y => ?_⟩
  have spec : c.eval [n] = Part.map (fun m => [m]) (f n) := h ⟨[n],rfl⟩
  have v : Valid c (init c [n]) :=
    Finset.some_mem_insertNone.mpr (tr_supports c Cont'.halt).1
  rw [initial,exact_result v]
  have aux (z : Source) : z ∈ eval (TM2.step tr) (init c [n]) ↔
      ∃ a ∈ c.eval [n], halt a = z := by
    erw [PartrecToTM2.tr_eval,Part.map_eq_map,Part.mem_map_iff]
    rfl
  simp only [aux,spec,Part.mem_map_iff]
  constructor
  · rintro ⟨_,⟨_,⟨m,h,rfl⟩,rfl⟩,rfl⟩
    exact ⟨m,h,rfl⟩
  · rintro ⟨m,h,rfl⟩
    exact ⟨_,⟨_,⟨m,h,rfl⟩,rfl⟩,rfl⟩

end ReasonAlgorithm
