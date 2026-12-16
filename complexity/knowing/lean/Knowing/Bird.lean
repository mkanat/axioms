module

public import Mathlib.LinearAlgebra.Matrix.Determinant.Bird.Defs
public import Mathlib.LinearAlgebra.Matrix.Determinant.Basic
import all Mathlib.LinearAlgebra.Matrix.Determinant.Bird.Correctness

/-!
# The matrix formulation of Bird's determinant recurrence

Mathlib exports the array implementation theorem. Its proof also
establishes the matrix identity. Use that intermediate result directly
so only the matrix version needs a tape cost here.
-/

namespace Knowing.BinaryMatrix

public theorem recurrence {n : ℕ} (A : Matrix (Fin n) (Fin n) ℤ) :
    A.det = BirdDet.Spec.birdDet A :=
  BirdDet.birdDetSpec_eq_det A

end Knowing.BinaryMatrix
