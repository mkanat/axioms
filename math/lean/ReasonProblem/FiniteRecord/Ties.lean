import ReasonProblem.FiniteRecord.Search

/-! For any one fixed matrix, its exact rational linear dependencies
are finite data. No procedure for finding them from approximations is
asserted here. Only the rational span of the finitely many entries
and one is used. -/
namespace ReasonProblem.FiniteRecord
open Classical
variable {X I : Type} [Primcodable X] [Fintype I] {f : X → Form I}

theorem Presented.ties (h : Presented f) (G : Sq I) :
    ComputablePred fun x => (f x).val G = 0 := by
  let z (ij : I × I) := G ij.1 ij.2
  let V := Submodule.span ℚ (insert (1:ℝ) (Set.range z))
  let : Module.Finite ℚ V := Module.Finite.span_of_finite ℚ ((Set.finite_range z).insert 1)
  let u : V := ⟨1,Submodule.mem_span_of_mem (Set.mem_insert _ _)⟩
  let w (ij : I × I) : V :=
    ⟨z ij,Submodule.mem_span_of_mem (Set.mem_insert_of_mem _ (Set.mem_range_self ij))⟩
  let y (x : X) : V := (f x).c • u + ∑ i, (f x).w i • w i
  have rep (x : X) : (y x:ℝ) = (f x).val G := by
    change V.subtype (y x) = _
    simp [y,Rat.smul_def,Form.val,u,w,z]
  let b := Module.finBasis ℚ V
  have coord (i : Fin (Module.finrank ℚ V)) :
      ComputablePred fun x => b.coord i (y x) = 0 := by
    have c : Calc fun x => (b.coord i (y x):ℝ) := by
      apply ((h.constant.mul (Calc.rat (b.coord i u))).add
        (Calc.sum Finset.univ
          (u := fun x j => ((f x).w j:ℝ)*(b.coord i (w j):ℝ))
          (fun j => (h.weight j).mul (Calc.rat _)))).change
      intro x
      simp [y,map_sum]
    exact (c.eq Calc.zero).of_eq fun _ => by simp
  apply (all_in Finset.univ (f := fun x i => b.coord i (y x) = 0) coord).of_eq
  intro x
  rw [← rep,Submodule.coe_eq_zero,b.ext_elem_iff]
  simp [Module.Basis.coord_apply]

end ReasonProblem.FiniteRecord
