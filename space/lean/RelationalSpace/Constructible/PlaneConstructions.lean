import RelationalSpace.Breakpoints.PlaneIncidence
import Mathlib.LinearAlgebra.AffineSpace.MidpointZero

/-! Midpoints, translations and parallels within the least intersection closure. -/
namespace RelationalSpace.Intersections
variable {S : Set (Pair ℝ)}

def firstTip (a b : Pair ℝ) : Pair ℝ :=
  let v := diff b a
  (a.1 - v.2, a.2 + v.1 + v.2)

def secondTip (a b : Pair ℝ) : Pair ℝ :=
  let v := diff b a
  (a.1 + v.1 + v.2, a.2 - v.1)

/-- The two equilateral tips define the perpendicular bisector as a constructible line. -/
theorem bisector_line {a b x : Pair ℝ} :
    Incident (.line (secondTip a b) (firstTip a b)) x ↔ distanceSq x a = distanceSq x b := by
  change det _ _ = 0 ↔ _
  rw [← sub_eq_zero (a := distanceSq x a)]
  have eq : det (diff x (secondTip a b)) (diff (firstTip a b) (secondTip a b)) =
      distanceSq x a - distanceSq x b := by
    dsimp [firstTip,secondTip,det,diff,distanceSq,form]; ring
  rw [eq]

theorem tips_mem (closed : Closed S) {a b : Pair ℝ} (ha : a ∈ S) (hb : b ∈ S) (ab : a ≠ b) :
    firstTip a b ∈ S ∧ secondTip a b ∈ S := by
  have circles := closed (.circle a a b) (.circle b a b) ⟨ha,ha,hb⟩ ⟨hb,ha,hb⟩ ⟨ab,ab,Or.inl ab.symm⟩
  constructor <;> apply circles <;> dsimp [Incident,firstTip,secondTip,distanceSq,form,diff] <;> ring

theorem dir_pos {a b : Pair ℝ} (ab : a ≠ b) : 0 < form (diff b a) :=
  form_pos _ (fun eq => ab ((diff_zero_iff _ _).mp eq).symm)

theorem tip_off_line {a b : Pair ℝ} (ab : a ≠ b) :
    det (diff b a) (diff (firstTip a b) a) ≠ 0 := by
  have eq : det (diff b a) (diff (firstTip a b) a) = form (diff b a) := by
    dsimp [firstTip,det,diff,form]; ring
  exact eq.trans_ne (dir_pos ab).ne'

theorem midpoint_mem (closed : Closed S) {a b : Pair ℝ} (ha : a ∈ S) (hb : b ∈ S) :
    directedPoint a b (1/2) ∈ S := by
  by_cases eq : a = b
  · subst b; simpa [directedPoint,along,diff] using ha
  obtain ⟨hp,hq⟩ := tips_mem closed ha hb eq
  have cross : det (diff b a) (diff (firstTip a b) (secondTip a b)) ≠ 0 := by
    have identity : det (diff b a) (diff (firstTip a b) (secondTip a b)) = 2 * form (diff b a) := by
      dsimp [det,diff,firstTip,secondTip,form]; ring
    exact identity.trans_ne (mul_ne_zero (by norm_num) (dir_pos eq).ne')
  have distinct : secondTip a b ≠ firstTip a b := fun h => cross (by rw [h]; simp [det,diff])
  apply closed (.line a b) (.line (secondTip a b) (firstTip a b)) ⟨ha,hb⟩ ⟨hq,hp⟩ ⟨eq,distinct,Or.inl cross⟩
  all_goals dsimp [Incident,det,diff,firstTip,secondTip,directedPoint,along]; ring

theorem midpoint_interpretation (a b : Pair ℝ) :
    euclidean (directedPoint a b (1/2)) = midpoint ℝ (euclidean a) (euclidean b) :=
  (euclidean_directed a b _).trans (lineMap_one_half _ _)

/-- The synthetic midpoint condition identifies exactly mathlib's midpoint,
including the coincident-endpoint convention. -/
theorem domain_midpoint_iff (closed : Closed S) (a b x : S) :
    (domainComparison S).Between a x b ∧ (domainComparison S).Congruent (x,a) (x,b) ↔
      euclidean x = midpoint ℝ (euclidean a) (euclidean b) := by
  rw [domain_between_iff closed,domain_congruent]
  constructor
  · rintro ⟨between,tie⟩
    have sum := dist_add_dist_eq_iff.mpr between
    rw [dist_comm (euclidean x) (euclidean a)] at tie
    apply eq_midpoint_of_dist_eq_half <;> linarith
  · rintro eq
    rw [eq]
    exact ⟨wbtw_midpoint ℝ _ _,by rw [dist_midpoint_left,dist_midpoint_right]⟩

theorem reflect_mem (closed : Closed S) {a b : Pair ℝ} (ha : a ∈ S) (hb : b ∈ S) :
    directedPoint a b 2 ∈ S := by
  by_cases eq : a = b
  · subst b; simpa [directedPoint,along,diff] using ha
  apply closed (.line a b) (.circle b a b) ⟨ha,hb⟩ ⟨hb,ha,hb⟩ ⟨eq,eq,trivial⟩
  all_goals dsimp [Incident,det,diff,distanceSq,form,directedPoint,along]; ring

/-- Completing a parallelogram by reflection in the midpoint also handles
collinear inputs and the zero displacement. -/
theorem translate_mem (closed : Closed S) {a b p : Pair ℝ} (ha : a ∈ S) (hb : b ∈ S) (hp : p ∈ S) :
    along p (diff b a) 1 ∈ S := by
  have h := reflect_mem closed ha (midpoint_mem closed hb hp)
  convert h using 1
  ext <;> dsimp [along,diff,directedPoint] <;> ring

/-- The line through a held point with a prescribed direction exists inside
the constructible domain, including when the point lies on the given line. -/
theorem parallel_through_exists (closed : Closed S) {a b : S} (ab : a ≠ b) (p : S) :
    ∃ q : S, p ≠ q ∧ domainParallel p q a b := by
  let q : S := ⟨_,translate_mem closed a.property b.property p.property⟩
  have dir : diff q p = diff b a := by ext <;> simp [q,diff,along]
  have distinct : p ≠ q := fun h => ab (Subtype.ext ((diff_zero_iff _ _).mp
    (dir.symm.trans (by rw [h]; simp [diff]))).symm)
  refine ⟨q,distinct,(domainParallel_iff closed distinct ab).mpr ?_⟩
  simp [dir,det,mul_comm]

private theorem scale_off_line (closed : Closed S) {o u x : Pair ℝ} (ho : o ∈ S) (hu : u ∈ S) (hx : x ∈ S)
    (t : ℝ) (hv : directedPoint o u t ∈ S) (independent : det (diff x o) (diff u o) ≠ 0) :
    directedPoint o x t ∈ S := by
  let v := directedPoint o u t
  let q := along v (diff x u) 1
  have hq : q ∈ S := translate_mem closed hu hx hv
  have ox : o ≠ x := fun eq => independent (by rw [eq]; simp [det,diff])
  have cross : det (diff x o) (diff q v) ≠ 0 := by
    have eq : det (diff x o) (diff q v) = -det (diff x o) (diff u o) := by
      dsimp [q,along,det,diff]; ring
    rwa [eq,neg_ne_zero]
  have vq : v ≠ q := fun h => cross (by rw [h]; simp [det,diff])
  apply closed (.line o x) (.line v q) ⟨ho,hx⟩ ⟨hv,hq⟩ ⟨ox,vq,Or.inl cross⟩
  all_goals dsimp [Incident,det,diff,along,directedPoint,v,q]; ring

/-- The parallel-line construction of §4.3 agrees with scaling in the model.
For a collinear input, the auxiliary point comes from two circles on the base. -/
theorem homothety_mem (closed : Closed S) {o u x : Pair ℝ} (ho : o ∈ S) (hu : u ∈ S) (hx : x ∈ S)
    (ou : o ≠ u) (t : ℝ) (hv : directedPoint o u t ∈ S) : directedPoint o x t ∈ S := by
  by_cases same : x = o
  · subst x; simpa [directedPoint,along,diff] using ho
  by_cases off : det (diff x o) (diff u o) ≠ 0
  · exact scale_off_line closed ho hu hx t hv off
  have dir : diff u o ≠ (0,0) := fun eq => ou ((diff_zero_iff _ _).mp eq).symm
  obtain ⟨r,hr⟩ := (line_param dir o x).mp (not_ne_iff.mp off)
  have rn : r ≠ 0 := fun eq => same (by simpa [eq,along] using hr)
  let w := firstTip o u
  have hw := (tips_mem closed ho hu ou).1
  have base : det (diff w o) (diff u o) ≠ 0 := by rw [direction_swap]; exact neg_ne_zero.mpr (tip_off_line ou)
  have scaled := scale_off_line closed ho hu hw t hv base
  apply scale_off_line closed ho hw hx t scaled
  rw [hr, det_along]
  simpa [diff,det] using mul_ne_zero rn (tip_off_line ou)

/-- Carry a scale from one base to another, even when the two origins differ. -/
theorem transfer_parameter (closed : Closed S) {a b o x : Pair ℝ}
    (ha : a ∈ S) (hb : b ∈ S) (ho : o ∈ S) (hx : x ∈ S) (ab : a ≠ b)
    (t : ℝ) (ht : directedPoint a b t ∈ S) : directedPoint o x t ∈ S := by
  let u := along o (diff b a) 1
  have different : o ≠ u := by
    intro eq
    apply ab
    exact Prod.ext (by have h := congrArg Prod.fst eq; dsimp [u,along,diff] at h; linarith)
      (by have h := congrArg Prod.snd eq; dsimp [u,along,diff] at h; linarith)
  apply homothety_mem closed ho (translate_mem closed ha hb ho) hx different t
  convert translate_mem closed ha ht ho using 1
  ext <;> dsimp [directedPoint,along,diff] <;> ring

/-- The scalar field here describes exactly the constructible positions on a
fixed line. Each closure proof uses only the three allowed intersections. -/
def parameterField (closed : Closed S) {o u : Pair ℝ} (ho : o ∈ S) (hu : u ∈ S) (ou : o ≠ u) : Subfield ℝ where
  carrier := {t | directedPoint o u t ∈ S}
  zero_mem' := by simpa [directedPoint,along] using ho
  one_mem' := by simpa [directedPoint,along,diff] using hu
  add_mem' := by
    intro t r ht hr
    change directedPoint o u (t+r) ∈ S
    convert translate_mem closed ho ht hr using 1
    ext <;> dsimp [directedPoint,along,diff] <;> ring
  neg_mem' := by
    intro t ht
    change directedPoint o u (-t) ∈ S
    convert reflect_mem closed ht ho using 1
    ext <;> dsimp [directedPoint,along,diff] <;> ring
  mul_mem' := by
    intro t r ht hr
    change directedPoint o u (t*r) ∈ S
    convert homothety_mem closed ho hu hr ou t ht using 1
    ext <;> dsimp [directedPoint,along,diff] <;> ring
  inv_mem' := by
    intro t ht
    change directedPoint o u t⁻¹ ∈ S
    by_cases zero : t = 0
    · simpa [zero,directedPoint,along] using ho
    have ne : o ≠ directedPoint o u t := by
      intro eq
      apply ou
      have e := congrArg (fun p => dist (euclidean o) (euclidean p)) eq
      rw [dist_self,euclidean_directed,dist_left_lineMap,Real.norm_eq_abs] at e
      exact euclidean_injective (dist_eq_zero.mp ((mul_eq_zero.mp e.symm).resolve_left (abs_ne_zero.mpr zero)))
    apply homothety_mem closed ho ht hu ne
    convert hu using 1
    ext <;> dsimp [directedPoint,along,diff] <;> field_simp <;> ring

theorem rational_ruler_mem (closed : Closed S) {o u : Pair ℝ} (ho : o ∈ S) (hu : u ∈ S)
    (q : ℚ) : directedPoint o u (q : ℝ) ∈ S := by
  by_cases eq : o = u
  · subst u; simpa [directedPoint,along,diff] using ho
  exact SubfieldClass.ratCast_mem (parameterField closed ho hu eq) q

end RelationalSpace.Intersections
