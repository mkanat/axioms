import RelationalSpace.Proportions.Constructions
import RelationalSpace.Breakpoints.Archimedean
import RelationalSpace.Proportions.Eudoxus

namespace RelationalSpace.Intersections
open QuadraticTower
variable {C M : Type} {A : Arithmetic C} (I : Interpretation A)

theorem Frame.equalRatio_iff (s : Frame M) (a b c d : s.Point × s.Point)
    (hb : 0 < s.segmentLength b) (hd : 0 < s.segmentLength d) :
    equalRatio s.ops s.catalog a b c d = true ↔ s.segmentLength a / s.segmentLength b =
      s.segmentLength c / s.segmentLength d := by
  rw [equalRatio, Bool.not_eq_true', Bool.eq_false_iff, ne_eq, nonzero_iff s.interp, not_ne_iff]
  simp only [sub, s.interp.add, s.interp.neg, s.interp.mul, ← sub_eq_add_neg, sub_eq_zero,
    pairSeparation, separation_val, ← euclidean_dist_sq]
  change s.segmentLength a ^ 2 * s.segmentLength d ^ 2 = s.segmentLength c ^ 2 * s.segmentLength b ^ 2 ↔ _
  have nonneg (p : s.Point × s.Point) : 0 ≤ s.segmentLength p := dist_nonneg
  rw [← mul_pow, ← mul_pow, sq_eq_sq₀ (mul_nonneg (nonneg a) hd.le) (mul_nonneg (nonneg c) hb.le),
    div_eq_div_iff hb.ne' hd.ne']

theorem Frame.eudoxus_iff (s : Frame M) (a b c d : s.Point × s.Point)
    (ha : 0 < s.segmentLength a) (hb : 0 < s.segmentLength b)
    (hc : 0 < s.segmentLength c) (hd : 0 < s.segmentLength d) :
    Eudoxus.SameRatio (s.segmentLength a) (s.segmentLength b) (s.segmentLength c) (s.segmentLength d) ↔
      equalRatio s.ops s.catalog a b c d = true :=
  (Eudoxus.archimedean_sameRatio_iff ha hb hc hd).trans (s.equalRatio_iff a b c d hb hd).symm

private theorem thales_det (o b d : Pair ℝ) (t u : ℝ) :
    det (diff (directedPoint o d u) (directedPoint o b t)) (diff d b) =
      (u-t) * det (diff b o) (diff d o) := by
  dsimp [directedPoint, along, diff, det]; ring

/-- For positive segments on two noncollinear rays, the finite parallel test
and the all-equimultiples definition of equal proportion give the same answer. -/
theorem Frame.thales_iff (s : Frame M) (o a b c d : s.Point)
    (independent : det (diff (s.pos b) (s.pos o)) (diff (s.pos d) (s.pos o)) ≠ 0)
    (first : ∃ t : ℝ, 0 < t ∧ s.pos a = directedPoint (s.pos o) (s.pos b) t)
    (second : ∃ u : ℝ, 0 < u ∧ s.pos c = directedPoint (s.pos o) (s.pos d) u) :
    parallel s.ops (s.catalog.address a) (s.catalog.address c) (s.catalog.address b) (s.catalog.address d) = true ↔
    Eudoxus.SameRatio (s.segmentLength (o,a)) (s.segmentLength (o,b))
      (s.segmentLength (o,c)) (s.segmentLength (o,d)) := by
  obtain ⟨t,ht,ha⟩ := first
  obtain ⟨u,hu,hc⟩ := second
  have bne : s.pos o ≠ s.pos b := fun e => independent (by rw [e]; simp [det,diff])
  have dne : s.pos o ≠ s.pos d := fun e => independent (by rw [e]; simp [det,diff])
  have hb : 0 < s.segmentLength (o,b) := dist_pos.mpr (euclidean_injective.ne bne)
  have hd : 0 < s.segmentLength (o,d) := dist_pos.mpr (euclidean_injective.ne dne)
  have scale {x y : s.Point} {v : ℝ} (h : 0 < v) (e : s.pos x = directedPoint (s.pos o) (s.pos y) v) :
      s.segmentLength (o,x) = v * s.segmentLength (o,y) := by
    simp only [segmentLength, e, euclidean_directed, dist_left_lineMap, Real.norm_eq_abs, abs_of_pos h]
  have eqA := scale ht ha
  have eqC := scale hu hc
  rw [parallel_spec s.interp, Eudoxus.archimedean_sameRatio_iff (eqA ▸ mul_pos ht hb) hb (eqC ▸ mul_pos hu hd) hd]
  change det (diff (s.pos c) (s.pos a)) (diff (s.pos d) (s.pos b)) = 0 ↔ _
  rw [ha,hc,thales_det,eqA,eqC,mul_div_cancel_right₀ _ hb.ne',mul_div_cancel_right₀ _ hd.ne']
  simp [independent, sub_eq_zero, eq_comm]

/-- The same scale applies to every input, including the center and inputs
on the reference line. All previous positions persist. -/
theorem Frame.homothety_spec (s : Frame M) (o u v x : s.Point) (ou : o ≠ u)
    (t : ℝ) (alongRay : s.pos v = directedPoint (s.pos o) (s.pos u) t) :
    let out := homothety s.ops s.catalog o u v x
    let value := coords s.interp ∘ out.stage.address
    Function.Injective value ∧ (∀ p, value (out.old p) = s.pos p) ∧
      value out.point = directedPoint (s.pos o) (s.pos x) t := by
  obtain ⟨inj,old,created⟩ := Catalog.insert_spec (coords s.interp) _ (same_iff s.interp) s.catalog
    (atParameter s.ops (s.catalog.address o) (delta s.ops (s.catalog.address x) (s.catalog.address o))
      (scaleFactor s.ops (s.catalog.address o) (s.catalog.address u) (s.catalog.address v))) s.unique
  refine ⟨inj,old,created.trans ?_⟩
  rw [coords_at, coords_delta, scaleFactor_val s.interp _ _ _ (fun e => ou (s.unique e).symm) t alongRay]
  rfl

end RelationalSpace.Intersections
