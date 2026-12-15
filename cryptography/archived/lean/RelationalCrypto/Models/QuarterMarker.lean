import RelationalCrypto.Models.ThreeRounds
import RelationalCrypto.Models.Fold
import RelationalCrypto.Models.Similarity

/-! The perpendicular bisector and the two auxiliary intersections used in
the designated signed compass swing of §5.3. -/

open RelationalSpace

namespace RelationalCrypto.ChordSwing
open Intersections
noncomputable section

def perpendicular (d : Pair ℝ) : Pair ℝ := (-(d.1+2*d.2),2*d.1+d.2)
def opposite (o x : Pair ℝ) := applyTurn o x (-1) 0

private theorem swap (a b : Pair ℝ) : distanceSq a b = distanceSq b a := by
  dsimp [distanceSq,diff,form]; ring

private theorem normal_sq (b y : Pair ℝ) :
    form (perpendicular (diff y b)) = 3*distanceSq b y := by
  dsimp [perpendicular,distanceSq,diff,form]; ring

/-- Reflecting the backward reference in the bisector gives the forward
quarter-turn of the input. This works in both public orientations. -/
theorem mirror_quarter (o b y : Pair ℝ) (ne : b ≠ y)
    (circle : distanceSq y o = distanceSq b o) (v : ℝ) :
    Fold.mirror b y (applyTurn o b 0 (-v)) = applyTurn o y 0 v := by
  have pos : 0 < distanceSq b y := dir_pos ne.symm
  have h := sub_eq_zero.mpr circle
  ext <;> dsimp [Fold.mirror,along] <;> field_simp [pos.ne']
  all_goals dsimp [Fold.side,applyTurn,distanceSq,form,diff] at *
  · linear_combination ((y.1-b.1)+v*((y.1-b.1)+2*(y.2-b.2))) * h
  · linear_combination ((y.2-b.2)-v*(2*(y.1-b.1)+(y.2-b.2))) * h

private theorem quarter_injective (o : Pair ℝ) {v : ℝ} (unit : 3*v^2 = 1) :
    Function.Injective (fun p => applyTurn o p 0 v) := by
  intro p q eq
  apply_fun (fun w => applyTurn o w 0 (-v)) at eq
  simpa only [undo o p (u := 0) (by simpa using unit),undo o q (u := 0) (by simpa using unit)] using eq

theorem back_fixed_iff {o b y : Pair ℝ} (ne : b ≠ y)
    (circle : distanceSq y o = distanceSq b o) {v : ℝ} (unit : 3*v^2=1) :
    Fold.side b y (applyTurn o b 0 (-v)) = 0 ↔ y = opposite o b := by
  rw [← Fold.mirror_fixed ne,mirror_quarter o b y ne circle]
  have antipode : applyTurn o (opposite o b) 0 v = applyTurn o b 0 (-v) := by
    simp [opposite,compose]
  rw [← antipode]
  exact (quarter_injective o unit).eq_iff

/-- The two diameter endpoints are all the common points of the tips' line
and the original circle. Their order is immaterial. -/
theorem diameter_hits (o b y : Pair ℝ) (ne : b ≠ y)
    (circle : distanceSq y o = distanceSq b o) (positive : 0 < distanceSq b o) :
    let D := distanceSq b o
    let n := perpendicular (diff y b)
    let t := Real.sqrt (D / form n)
    let endpoints (w : Pair ℝ) := Incident (.line (secondTip b y) (firstTip b y)) w ∧ distanceSq w o = D
    along o n t ≠ along o n (-t) ∧ ∀ w, endpoints w ↔ w = along o n t ∨ w = along o n (-t) := by
  intro D n t endpoints
  have npos : 0 < form n := (normal_sq b y).trans_gt (mul_pos (by norm_num) (dir_pos ne.symm))
  have nn : n ≠ (0,0) := by intro zero; simp [zero,form] at npos
  have tpos : 0 < t := Real.sqrt_pos.mpr (div_pos positive npos)
  have tsq : t^2 = D / form n := Real.sq_sqrt (div_pos positive npos).le
  have on (w : Pair ℝ) : Incident (.line (secondTip b y) (firstTip b y)) w ↔ det (diff w o) n = 0 := by
    rw [bisector_line]
    have identity : det (diff w o) n = (distanceSq w b-distanceSq w y) + (distanceSq y o-distanceSq b o) := by
      dsimp [det,diff,n,perpendicular,distanceSq,form]; ring
    rw [identity,circle,sub_self,add_zero,sub_eq_zero]
  have radius (s : ℝ) : distanceSq (along o n s) o = s^2*form n := by dsimp [distanceSq,diff,along,form]; ring
  have inject : Function.Injective (along o n) := by
    intro u v h
    obtain ⟨hx,hy⟩ := Prod.ext_iff.mp h
    dsimp [along] at hx hy
    by_contra diff
    apply nn
    apply Prod.ext <;> apply (mul_eq_zero.mp (show (u-v)*_ = 0 by first | linear_combination hx | linear_combination hy)).resolve_left (sub_ne_zero.mpr diff)
  refine ⟨inject.ne (by linarith),fun w => ?_⟩
  change Incident _ w ∧ distanceSq w o = D ↔ _
  rw [on,line_param nn]
  constructor
  · rintro ⟨⟨u,rfl⟩,inc⟩
    rw [radius] at inc
    have sq : u^2=t^2 := (eq_div_iff npos.ne').mpr inc |>.trans tsq.symm
    exact (sq_eq_sq_iff_eq_or_eq_neg.mp sq).imp (congrArg _) (congrArg _)
  · rintro (rfl | rfl)
    · exact ⟨⟨t,rfl⟩,by rw [radius,tsq,div_mul_cancel₀ _ npos.ne']⟩
    · exact ⟨⟨-t,rfl⟩,by rw [radius,neg_sq,tsq,div_mul_cancel₀ _ npos.ne']⟩

/-- Either diameter endpoint serves as the auxiliary circle center. Away
from the fixed branch its two results are precisely the backward reference
and its mirror, so an identity test suffices in either enumeration order. -/
theorem auxiliary_hits {S : Set (Pair ℝ)} (closed : Closed S) (c : CircleCipher.Circle S)
    (b y back h : c.Boundary) (ne : b ≠ y)
    (axis : Fold.side b.val y.val h.val = 0) (off : Fold.side b.val y.val back.val ≠ 0) :
    ∃ q : c.Boundary, q.val.val = Fold.mirror b.val y.val back.val ∧ back ≠ q ∧
      ∀ w : c.Boundary, distanceSq w.val h.val = distanceSq h.val back.val ↔ w = back ∨ w = q := by
  have different : b.val.val ≠ y.val.val := fun eq => ne (Subtype.ext (Subtype.ext eq))
  have center : Fold.side b.val y.val c.center = 0 := by
    rw [Fold.side,swap _ y.val,swap _ b.val,y.property,b.property,sub_self]
  have dist_eq (p : Pair ℝ) (onAxis : Fold.side b.val y.val p = 0) :
      distanceSq (Fold.mirror b.val y.val back.val) p = distanceSq back.val p := by
    rw [swap _ p,swap back.val p]
    exact ((Fold.bisects_reflection different off p).mpr onAxis).symm
  let q : c.Boundary := ⟨⟨_,Fold.mirror_mem closed b.val.property y.val.property back.val.property different⟩,
    (dist_eq _ center).trans back.property⟩
  have bq : back ≠ q := fun eq => off ((Fold.mirror_fixed different _).mp
    (congrArg (fun z : c.Boundary => z.val.val) eq.symm))
  have hne : h.val ≠ c.center := by
    have pos : 0 < distanceSq h.val c.center := h.property.trans_gt
      (dir_pos (Subtype.val_injective.ne c.distinct).symm)
    intro same
    simp [same,distanceSq,diff,form] at pos
  have tie : distanceSq back.val h.val = distanceSq q.val h.val := (dist_eq _ axis).symm
  refine ⟨q,rfl,bq,fun w => ?_⟩
  rw [swap h.val back.val]
  constructor
  · intro hit
    exact ((c.distance_fiber h.val hne back q w tie hit.symm).resolve_left bq).imp Eq.symm Eq.symm
  · rintro (rfl | rfl)
    · rfl
    · exact tie.symm

/-- Interpret the ordered public quarter-turn reference from its distances:
a circle point equidistant from the ends of the base diameter is one of the
two quarter turns. The determinant of the supplied reference picks its sense. -/
theorem reference_quarter (o b f : Pair ℝ) (pos : 0 < distanceSq b o)
    (onCircle : distanceSq f o = distanceSq b o)
    (tie : distanceSq f b = distanceSq f (opposite o b)) :
    f = applyTurn o b 0 (if 0 < det (diff b o) (diff f o) then Real.sqrt (1/3) else -Real.sqrt (1/3)) := by
  let D := distanceSq b o
  have identity : distanceSq f b + distanceSq f (opposite o b) = 2*(distanceSq f o+D) := by
    dsimp [D,opposite,applyTurn,distanceSq,form,diff]; ring
  have chord : distanceSq f b = 2*D := by rw [← tie,onCircle] at identity; linarith
  have opening : Opening D (2*D) := ⟨by dsimp [D]; linarith,by dsimp [D]; linarith⟩
  have eq := unique_result opening rfl onCircle chord
  have value : cosine D (2*D) = 0 := by simp [cosine,show D ≠ 0 from pos.ne']
  simpa [result,transverse,value] using eq

/-- Together with diameter_hits and auxiliary_hits this also covers a reused
reference, the fixed antipode, and either sign of the public orientation. -/
theorem marker_branches {o b y : Pair ℝ} (circle : distanceSq y o = distanceSq b o) (v : ℝ) :
    (if y = b then applyTurn o b 0 v
     else if Fold.side b y (applyTurn o b 0 (-v)) = 0 then applyTurn o b 0 (-v)
     else Fold.mirror b y (applyTurn o b 0 (-v))) = applyTurn o y 0 v := by
  split
  next eq => rw [eq]
  next ne =>
    rw [← mirror_quarter o b y (Ne.symm ne) circle v]
    split
    next fixed => exact ((Fold.mirror_fixed (Ne.symm ne) _).mpr fixed).symm
    next => rfl

end
end RelationalCrypto.ChordSwing
