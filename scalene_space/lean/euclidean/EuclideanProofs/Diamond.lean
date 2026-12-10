import EuclideanProofs.Ruler
import Mathlib.Analysis.InnerProductSpace.PiL2
import Mathlib.Tactic.FinCases

noncomputable section
namespace ScaleneSpace.External.Diamond
open Four

abbrev Space := EuclideanSpace ℝ (Fin 3)

def point (lifted : Bool) (i : Four) : Space :=
  let p := Euclidean.diagram lifted i
  WithLp.toLp 2 ![(p.x.length : ℝ),p.y.length,p.z.length]

/-- Match both finite certificates to the usual Euclidean distance. -/
theorem squared_distance (lifted : Bool) (i j : Four) :
    dist (point lifted i) (point lifted j)^2 =
      ((Euclidean.squared (Euclidean.diagram lifted i) (Euclidean.diagram lifted j)).length : ℝ) := by
  rw [EuclideanSpace.dist_sq_eq, Fin.sum_univ_three]
  cases lifted <;> cases i <;> cases j <;>
    norm_num [point,Euclidean.diagram,Real.dist_eq,Euclidean.squared,Euclidean.square,Euclidean.tiles,Strip.gap]

theorem paper_ranking (lifted : Bool) (s t : Side Four) :
    cmp (length (point lifted) s) (length (point lifted) t) =
      Euclidean.compareSides (Euclidean.diagram lifted) s.first s.second t.first t.second := by
  have sqcmp (x y : ℝ) (hx : 0 ≤ x) (hy : 0 ≤ y) : cmp x y = cmp (x^2) (y^2) := by
    simp [cmp,sq_lt_sq₀ hx hy,sq_eq_sq₀ hx hy]
  unfold length
  rw [sqcmp _ _ dist_nonneg dist_nonneg]
  rw [squared_distance,squared_distance,row_cmp]
  rfl

private theorem origin (lifted : Bool) : point lifted b = 0 := by
  ext i; fin_cases i <;> rfl

private theorem plane_fourth : point false d = point false a + point false c := by
  ext i; fin_cases i <;> norm_num [point,Euclidean.diagram]

private def plane := ![point false a,point false c]
private def space := ![point true a,point true c,point true d]

private theorem plane_independent : LinearIndependent ℝ plane := by
  apply Fintype.linearIndependent_iff.mpr
  intro v h i
  rw [Fin.sum_univ_two] at h
  have coord (j : Fin 3) := congrArg (fun z : Space => z j) h
  have x := coord 0
  have y := coord 1
  norm_num [plane,point,Euclidean.diagram] at x y
  fin_cases i <;> assumption

private theorem space_independent : LinearIndependent ℝ space := by
  apply Fintype.linearIndependent_iff.mpr
  intro v h i
  rw [Fin.sum_univ_three] at h
  have coord (j : Fin 3) := congrArg (fun z : Space => z j) h
  have x := coord 0
  have y := coord 1
  have z := coord 2
  norm_num [space,point,Euclidean.diagram] at x y z
  fin_cases i <;> dsimp <;> linarith

theorem exact_dimensions :
    Module.finrank ℝ (vectorSpan ℝ (Set.range (point false))) = 2 ∧
    Module.finrank ℝ (vectorSpan ℝ (Set.range (point true))) = 3 := by
  have span (l : Bool) : vectorSpan ℝ (Set.range (point l)) = Submodule.span ℝ (Set.range (point l)) := by
    rw [vectorSpan_range_eq_span_range_vsub_right ℝ (point l) b,origin]; simp
  have pl : Submodule.span ℝ (Set.range (point false)) = Submodule.span ℝ (Set.range plane) := by
    apply le_antisymm <;> apply Submodule.span_le.mpr
    · rintro _ ⟨i,rfl⟩
      have ha := Submodule.subset_span (Set.mem_range_self (f := plane) 0) (R := ℝ)
      have hc := Submodule.subset_span (Set.mem_range_self (f := plane) 1) (R := ℝ)
      cases i
      · exact ha
      · rw [origin]; exact Submodule.zero_mem _
      · exact hc
      · rw [plane_fourth]; exact Submodule.add_mem _ ha hc
    · rintro _ ⟨i,rfl⟩; apply Submodule.subset_span
      fin_cases i
      · exact ⟨a,rfl⟩
      · exact ⟨c,rfl⟩
  have sp : Submodule.span ℝ (Set.range (point true)) = Submodule.span ℝ (Set.range space) := by
    apply le_antisymm <;> apply Submodule.span_le.mpr
    · rintro _ ⟨i,rfl⟩
      cases i
      · exact Submodule.subset_span (Set.mem_range_self (f := space) 0)
      · rw [origin]; exact Submodule.zero_mem _
      · exact Submodule.subset_span (Set.mem_range_self (f := space) 1)
      · exact Submodule.subset_span (Set.mem_range_self (f := space) 2)
    · rintro _ ⟨i,rfl⟩; apply Submodule.subset_span
      fin_cases i
      · exact ⟨a,rfl⟩
      · exact ⟨c,rfl⟩
      · exact ⟨d,rfl⟩
  rw [span,span,pl,sp,finrank_span_eq_card plane_independent,finrank_span_eq_card space_independent]
  simp

end ScaleneSpace.External.Diamond
