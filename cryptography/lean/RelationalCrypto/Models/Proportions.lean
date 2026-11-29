import RelationalCrypto.Observer.Proportions
import RelationalCrypto.Models.PlaneGeometry
import RelationalCrypto.Eudoxus

namespace RelationalCrypto.Intersections
open QuadraticTower
variable {C M : Type} {A : Arithmetic C} (I : Interpretation A)

private theorem along_add (p d : Pair ℝ) (s t : ℝ) :
    along (along p d s) d t = along p d (s+t) := by
  ext <;> dsimp [along] <;> ring

private theorem copyAddresses_spec (d p : Pair C) (marks : List M) :
    (copyAddresses A d p marks).map (coords I) =
      (List.range marks.length).map (fun n : ℕ => along (coords I p) (coords I d) ((n : ℝ)+1)) := by
  induction marks generalizing p with
  | nil => rfl
  | cons _ rest ih =>
    simp only [copyAddresses, List.map_cons, coords_at, I.one, ih, List.length_cons, List.range_succ_eq_map,
      List.map_map, List.cons.injEq]
    constructor
    · norm_num
    · apply List.map_congr_left
      intro n _
      simp [along_add, Nat.cast_succ, add_comm]

/-- The returned labels include each successive equimultiple of the given
segment, and old positions persist through all requested placements. -/
theorem Frame.copiesAlong_spec (s : Frame M) (a b : s.Point) (ms : List M) :
    let out := copiesAlong s.ops s.catalog a b ms
    let value := coords s.interp ∘ out.stage.address
    Function.Injective value ∧ (∀ p, value (out.old p) = s.pos p) ∧
    out.points.map value = (List.range ms.length).map (fun n : ℕ => directedPoint (s.pos a) (s.pos b) ((n : ℝ)+1)) := by
  obtain ⟨inj,old,created⟩ := Catalog.insertAll_spec (coords s.interp) _ (same_iff s.interp) s.catalog
    (copyAddresses s.ops (delta s.ops (s.catalog.address b) (s.catalog.address a)) (s.catalog.address a) ms) s.unique
  refine ⟨inj,old,created.trans ?_⟩
  simpa only [coords_delta, directedPoint, pos, Function.comp_apply] using
    copyAddresses_spec s.interp (delta s.ops (s.catalog.address b) (s.catalog.address a)) (s.catalog.address a) ms

noncomputable def Frame.segmentLength (s : Frame M) (p : s.Point × s.Point) := dist (euclidean (s.pos p.1)) (euclidean (s.pos p.2))

theorem Frame.copied_endpoint (s : Frame M) (a b : s.Point) (ms : List M) (mark : M) :
    let out := copiesAlong s.ops s.catalog a b (mark :: ms)
    ∃ p ∈ out.points, coords s.interp (out.stage.address p) = directedPoint (s.pos a) (s.pos b) (ms.length+1 : ℝ) := by
  let out := copiesAlong s.ops s.catalog a b (mark :: ms)
  have all := (s.copiesAlong_spec a b (mark :: ms)).2.2
  have last : ms.length ∈ List.range (mark :: ms).length := List.mem_range.mpr (Nat.lt_succ_self _)
  have hit := List.mem_map_of_mem (f := fun n : ℕ => directedPoint (s.pos a) (s.pos b) ((n:ℝ)+1)) last
  rw [← all] at hit
  exact List.mem_map.mp hit

/-- After the first transported segment is set on a ray, some finite mark
record carries the chain strictly past any specified distance. -/
theorem Frame.copies_exceed (s : Frame M) (a b : s.Point) (ab : a ≠ b) (r : ℝ) :
    ∃ ms : List M, let out := copiesAlong s.ops s.catalog a b ms
      ∃ p ∈ out.points, r < dist (euclidean (s.pos a)) (euclidean (coords s.interp (out.stage.address p))) := by
  have pos : 0 < s.segmentLength (a,b) := dist_pos.mpr (euclidean_injective.ne (fun e => ab (s.unique e)))
  obtain ⟨n,hn⟩ := exists_nat_gt (r / s.segmentLength (a,b))
  let ms := List.replicate n s.catalog.mark
  obtain ⟨p,mem,eq⟩ := s.copied_endpoint a b ms s.catalog.mark
  refine ⟨s.catalog.mark :: ms,p,mem,?_⟩
  rw [eq,euclidean_directed,dist_left_lineMap,Real.norm_eq_abs,abs_of_nonneg (by positivity)]
  change r < (ms.length+1 : ℝ) * s.segmentLength (a,b)
  simp only [ms, List.length_replicate]
  linarith only [(div_lt_iff₀ pos).mp hn,pos]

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

theorem parallel_spec (a b c d : Pair C) :
    parallel A a b c d = true ↔ det (diff (coords I b) (coords I a)) (diff (coords I d) (coords I c)) = 0 := by
  rw [parallel, Bool.not_eq_true', Bool.eq_false_iff, ne_eq, nonzero_iff I, not_ne_iff, wedge_val,
    coords_delta, coords_delta]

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

private theorem scaleFactor_val (o u v : Pair C) (different : coords I u ≠ coords I o) (t : ℝ)
    (alongRay : coords I v = directedPoint (coords I o) (coords I u) t) :
    I.val (scaleFactor A o u v) = t := by
  have components (p : Pair C) :
      I.val (delta A p o).1 = (coords I p).1-(coords I o).1 ∧
      I.val (delta A p o).2 = (coords I p).2-(coords I o).2 :=
    ⟨congrArg Prod.fst (coords_delta I p o),congrArg Prod.snd (coords_delta I p o)⟩
  unfold scaleFactor
  dsimp only
  split
  next yes =>
    have ne := (nonzero_iff I _).mp yes
    rw [(components u).1] at ne
    rw [I.mul,I.inv,(components v).1,(components u).1,alongRay]
    dsimp [directedPoint,along,diff]
    field_simp
    ring
  next no =>
    have zero : I.val (delta A u o).1 = 0 := not_ne_iff.mp (fun h => no ((nonzero_iff I _).mpr h))
    rw [(components u).1,sub_eq_zero] at zero
    have ne : (coords I u).2-(coords I o).2 ≠ 0 := sub_ne_zero.mpr (fun eq => different (Prod.ext zero eq))
    rw [I.mul,I.inv,(components v).2,(components u).2,alongRay]
    dsimp [directedPoint,along,diff]
    field_simp
    ring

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

end RelationalCrypto.Intersections
