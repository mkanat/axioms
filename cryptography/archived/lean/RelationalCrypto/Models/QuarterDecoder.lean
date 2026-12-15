import RelationalCrypto.Models.CircleCoordinates
import Mathlib.Logic.Equiv.Fin.Rotate

/-! The four quarter-turn positions instantiate the recovery theorem. Fin 4
indexes the four public representatives in this external verification. -/
open RelationalSpace
namespace RelationalCrypto.QuarterDecoder
open Intersections AngularSwing CircleCipher ChordSwing
noncomputable section

private def direction : Fin 4 → ℂ := ![1,Complex.I,-1,-Complex.I]

variable (setup : Set (Pair ℝ)) (c : Circle (generated (Frame.seed.domain ∪ setup)))

def representative (i : Fin 4) : c.Boundary := by
  refine ⟨⟨position c (direction i),?_⟩,?_⟩
  · obtain ⟨K,roots,domain,_⟩ := generated_coordinate_field setup
    apply position_mem roots domain c <;> fin_cases i <;> simp [direction]
  · change distanceSq (position c (direction i)) c.center = c.radiusSq
    unfold position
    rw [radius_turn,circle_radius]
    have unit := handed_unit c.left
    fin_cases i <;> simp [direction,unit]

private theorem rep_val (i : Fin 4) :
    (representative setup c i).val.val = position c (direction i) := rfl

/-- A geometrical positive quarter-turn implements the cyclic permutation. -/
theorem turn (i : Fin 4) : applyTurn c.center (representative setup c i).val 0 (handed c.left) =
    (representative setup c (finRotate 4 i)).val.val := by
  simp only [rep_val,position,compose,finRotate_apply]
  have unit := handed_unit c.left
  fin_cases i <;> norm_num [direction] <;> congr 1 <;> nlinarith

theorem separated {R : ℝ} (scale : c.radiusSq = R^2) {i j : Fin 4} (ne : i ≠ j) :
    2*R^2 ≤ dist (euclidean (representative setup c i).val) (euclidean (representative setup c j).val)^2 := by
  let v := handed c.left
  have formula (u w y z : ℝ) :
      distanceSq (applyTurn c.center c.base u (v*w)) (applyTurn c.center c.base y (v*z)) =
      distanceSq c.base c.center * ((u-y)^2+(w-z)^2) := by
    have unit : 3*v^2=1 := handed_unit c.left
    dsimp [distanceSq,form,diff,applyTurn]
    linear_combination (w-z)^2 * (((c.base.val.1-c.center.val.1)^2) +
      (c.base.val.1-c.center.val.1)*(c.base.val.2-c.center.val.2)+(c.base.val.2-c.center.val.2)^2)*unit
  rw [euclidean_dist_sq,rep_val,rep_val,position,position,formula,circle_radius,scale]
  fin_cases i <;> fin_cases j <;> first | exact False.elim (ne rfl) | (norm_num [direction]; nlinarith [sq_nonneg R])

def snap (R : ℝ) (p : c.Boundary) : Fin 4 :=
  let near (i : Fin 4) := dist (euclidean p.val) (euclidean (representative setup c i).val) < R/2
  if near 0 then 0 else if near 1 then 1 else if near 2 then 2 else 3

theorem in_arc {R : ℝ} (radius : 0 < R) (scale : c.radiusSq = R^2) (i : Fin 4) (p : c.Boundary)
    (near : dist (euclidean p.val) (euclidean (representative setup c i).val) < R/2) :
    snap setup c R p = i := by
  have unique (j : Fin 4) (different : j ≠ i) :
      ¬dist (euclidean p.val) (euclidean (representative setup c j).val) < R/2 := by
    intro h
    have triangle := dist_triangle (euclidean (representative setup c j).val) (euclidean p.val)
      (euclidean (representative setup c i).val)
    rw [dist_comm (euclidean (representative setup c j).val) (euclidean p.val)] at triangle
    have close : dist (euclidean (representative setup c j).val) (euclidean (representative setup c i).val) < R := by linarith
    have sq := (sq_lt_sq₀ dist_nonneg radius.le).mpr close
    nlinarith only [sq,separated setup c scale different,sq_nonneg R]
  have test (j : Fin 4) : dist (euclidean p.val) (euclidean (representative setup c j).val) < R/2 ↔ j = i := by
    constructor
    · intro h
      by_contra ne
      exact unique j ne h
    · rintro rfl
      exact near
  simp only [snap,test]
  fin_cases i <;> decide

theorem reliable {R : ℝ} (radius : 0 < R) (scale : c.radiusSq = R^2)
    (rs : List (Equiv.Perm (Fin 4))) {i j k : Fin 4}
    (enc : Recovery.Execution (fun s p => dist (euclidean p.val) (euclidean (representative setup c s).val) ≤ R/4)
      (snap setup c R) rs i j)
    (dec : Recovery.Execution (fun s p => dist (euclidean p.val) (euclidean (representative setup c s).val) ≤ R/4)
      (snap setup c R) (Recovery.inverse rs) j k) : k = i :=
  Recovery.reliable_recovery (fun _ _ h => lt_of_le_of_lt h (by linarith : R/4 < R/2))
    (in_arc setup c radius scale) enc dec

end
end RelationalCrypto.QuarterDecoder
