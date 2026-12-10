import EuclideanProofs.Square

/-! Finite extensions inside an already realized five-point frame (§19). -/

noncomputable section
namespace ScaleneSpace.External
open Five
variable {V : Type} [NormedAddCommGroup V] [InnerProductSpace ℝ V]

/-- Parameters belong to the Euclidean interpretation. Each list contains just
the parameters of the marks currently present on that axis. -/
structure AxisMarks where
  marks : Finset ℝ
  present : marks.Nonempty

def AxisMarks.initial : AxisMarks := ⟨{-1,0,1}, by simp⟩

inductive AxisRequest (s : AxisMarks)
  | left | right | bisect (x y : s.marks) (distinct : x ≠ y)

def AxisRequest.target {s : AxisMarks} : AxisRequest s → ℝ
  | .left => s.marks.min' s.present - 1
  | .right => s.marks.max' s.present + 1
  | .bisect x y _ => midpoint ℝ x.val y.val

def AxisMarks.step (s : AxisMarks) (q : AxisRequest s) : AxisMarks :=
  ⟨insert q.target s.marks, Finset.insert_nonempty ..⟩

def axisPoint (origin direction : V) (t : ℝ) := origin + t • direction

theorem axis_dist (o v : V) (x y : ℝ) :
    dist (axisPoint o v x) (axisPoint o v y) = |x-y| * ‖v‖ := by
  rw [axisPoint,axisPoint,dist_add_left,dist_eq_norm,← sub_smul,norm_smul,Real.norm_eq_abs]

theorem axis_midpoint (o v : V) (x y : ℝ) :
    axisPoint o v (midpoint ℝ x y) = midpoint ℝ (axisPoint o v x) (axisPoint o v y) := by
  simp only [axisPoint,midpoint_eq_smul_add,invOf_eq_inv,smul_eq_mul]
  module

theorem axis_extension (o v : V) (s : AxisMarks) :
    dist (axisPoint o v (AxisRequest.left (s := s)).target) (axisPoint o v (s.marks.min' s.present)) = ‖v‖ ∧
    dist (axisPoint o v (AxisRequest.right (s := s)).target) (axisPoint o v (s.marks.max' s.present)) = ‖v‖ ∧
    (∀ t ∈ s.marks, (AxisRequest.left (s := s)).target < t ∧ t < (AxisRequest.right (s := s)).target) := by
  simp only [axis_dist,AxisRequest.target,sub_sub_cancel_left,add_sub_cancel_left]
  refine ⟨by norm_num,by norm_num,?_⟩
  intro t ht
  constructor <;> linarith [Finset.min'_le _ _ ht,Finset.le_max' _ _ ht]

structure Axes where
  horizontal : AxisMarks
  vertical : AxisMarks

inductive Axes.Step (s : Axes) : Axes → Prop
  | horizontal (q : AxisRequest s.horizontal) : s.Step ⟨s.horizontal.step q,s.vertical⟩
  | vertical (q : AxisRequest s.vertical) : s.Step ⟨s.horizontal,s.vertical.step q⟩

inductive Axes.Steps (s : Axes) : Axes → Prop
  | same : s.Steps s
  | next : s.Steps t → t.Step u → s.Steps u

def Axes.positions (s : Axes) (o v w : V) : Set V :=
  axisPoint o v '' (s.horizontal.marks : Set ℝ) ∪ axisPoint o w '' (s.vertical.marks : Set ℝ)

theorem Axes.Steps.includes {s t : Axes} (steps : s.Steps t) (o v w : V) :
    s.positions o v w ⊆ t.positions o v w := by
  induction steps with
  | same => exact Set.Subset.rfl
  | next _ step ih =>
    apply Set.Subset.trans ih
    cases step <;> apply Set.union_subset_union <;> apply Set.image_mono <;>
      first | exact Set.Subset.rfl | exact fun _ h => Finset.mem_insert_of_mem h

/-- Once marks are included at their old positions, all their old side and gap
comparisons are exactly the original ones, even across the two axes. -/
theorem axes_preserve {s t : Axes} (steps : s.Steps t) (o v w : V)
    {S : Stage P} (f : P → s.positions o v w) (r : Realizes S (fun p => (f p).val)) :
    ∃ g : P → t.positions o v w, (∀ p, (g p).val = (f p).val) ∧
      Realizes S (fun p => (g p).val) :=
  ⟨fun p => ⟨(f p).val,steps.includes o v w (f p).property⟩,fun _ => rfl,r⟩

/-- The origins and directions used in the finite construction are supplied
by the given realization; the initial marks are exactly its five named points. -/
theorem axes_initial {S : Stage P} {L : Labels Five P} (h : CrossChoices S L)
    {f : P → V} (r : Realizes S f) :
    let F := f ∘ L.point
    let o := F b
    let v := F c - o
    let w := F d - o
    ‖v‖ = ‖w‖ ∧ 0 < ‖v‖ ∧
      Set.range F = (Axes.mk .initial .initial).positions o v w := by
  dsimp only
  let F := f ∘ L.point
  let o := F b
  let v := F c - o
  let w := F d - o
  have cb : dist (F c) o = dist (F a) o := (dist_comm ..).trans
    (cmp_eq.mp ((r.sides _ _).trans h.base.equalParts)).symm
  have db : dist (F d) o = dist (F a) o := (dist_comm ..).trans
    (cmp_eq.mp ((r.sides _ _).trans h.firstArm))
  have ac := r.mid h.base
  have de := r.mid h.shared_midpoint
  change o = midpoint ℝ (F a) (F c) at ac
  change o = midpoint ℝ (F d) (F e) at de
  have left : axisPoint o v (-1) = F a := by
    calc
      _ = (2:ℝ) • o - F c := by dsimp [axisPoint,v]; module
      _ = F a := by rw [ac,midpoint_eq_smul_add,invOf_eq_inv]; module
  have down : axisPoint o w (-1) = F e := by
    calc
      _ = (2:ℝ) • o - F d := by dsimp [axisPoint,w]; module
      _ = F e := by rw [de,midpoint_eq_smul_add,invOf_eq_inv]; module
  have right : axisPoint o v 1 = F c := by simp [axisPoint,v]
  have up : axisPoint o w 1 = F d := by simp [axisPoint,w]
  refine ⟨by simpa only [dist_eq_norm] using cb.trans db.symm,
    by simpa only [Function.comp_apply,dist_eq_norm] using dist_pos.mpr (r.injective.ne h.base.yz.symm),?_⟩
  have center (z : V) : axisPoint o z 0 = o := by simp [axisPoint]
  change Set.range F = axisPoint o v '' _ ∪ axisPoint o w '' _
  ext x
  simp only [AxisMarks.initial,Finset.coe_insert,Finset.coe_singleton,Set.image_insert_eq,
    Set.image_singleton,Set.mem_union,Set.mem_insert_iff,Set.mem_singleton_iff,left,right,up,down,
    center]
  constructor
  · rintro ⟨i,rfl⟩; cases i <;> tauto
  · intro hx
    rcases hx with (h | h | h) | (h | h | h) <;> subst x <;> exact ⟨_,rfl⟩

end ScaleneSpace.External
