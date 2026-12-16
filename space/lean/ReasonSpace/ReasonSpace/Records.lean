import Mathlib.Analysis.InnerProductSpace.GramMatrix
import Mathlib.Analysis.Matrix.Order

noncomputable section
namespace ReasonSpace
open scoped Matrix MatrixOrder

theorem vectors {P : Type*} [Fintype P] {M : Matrix P P ℝ} (h : M.PosSemidef) :
    ∃ p : P → EuclideanSpace ℝ P, M = Matrix.gram ℝ p := by
  classical
  obtain ⟨B,rfl⟩ := CStarAlgebra.nonneg_iff_eq_star_mul_self.mp h.nonneg
  refine ⟨fun i => WithLp.toLp 2 (fun j => B j i),?_⟩
  ext i j
  simp [Matrix.star_eq_conjTranspose,Matrix.mul_apply,EuclideanSpace.inner_eq_star_dotProduct,
    dotProduct,mul_comm]

end ReasonSpace
