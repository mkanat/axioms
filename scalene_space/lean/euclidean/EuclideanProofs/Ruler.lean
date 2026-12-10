import EuclideanProofs.Realization

noncomputable section
namespace ScaleneSpace.External
variable {V W : Type} [NormedAddCommGroup V] [InnerProductSpace ℝ V]
  [NormedAddCommGroup W] [InnerProductSpace ℝ W]

theorem row_cmp (x y : Strip.Record) :
    cmp (x.length : ℝ) (y.length : ℝ) = Strip.read x y := by
  induction x generalizing y with
  | nil =>
    cases y with
    | nil => norm_num [cmp,Strip.read]
    | cons v y => exact cmp_lt.mpr (by simp; positivity)
  | cons u x ih =>
    cases y with
    | nil => simp [cmp,Strip.read]; split_ifs <;> first | rfl | linarith [Nat.cast_nonneg (α := ℝ) x.length]
    | cons v y => simpa [cmp,Strip.read] using ih y

private theorem row_gap (x y : Strip.Record) :
    ((Strip.gap x y).length : ℝ) = |(x.length : ℝ) - y.length| := by
  induction x generalizing y with
  | nil =>
    cases y with
    | nil => simp [Strip.gap]
    | cons v y =>
      simp only [Strip.gap,List.length_cons,List.length_nil,Nat.cast_add,Nat.cast_one,Nat.cast_zero,zero_sub,abs_neg]
      exact (abs_of_nonneg (by positivity)).symm
  | cons u x ih => cases y <;> simp [Strip.gap,ih,abs_of_nonneg (by positivity : 0 ≤ (x.length:ℝ) + 1)]

def coordinate (R : Ruler) (p : R.Point) : ℝ := (R.layout.address p).length

theorem ruler_exists (R : Ruler) : Realizes R.stage (coordinate R) := by
  have side (s : Side R.Point) : length (coordinate R) s = ((R.layout.strip s).length : ℝ) := by
    simpa only [length,coordinate,Real.dist_eq,Layout.strip] using (row_gap ..).symm
  have item (i : Item R.stage.toSides) :
      measure (coordinate R) i = ((R.layout.records.value i).length : ℝ) := by
    cases i with
    | side s => exact side s
    | gap g =>
      change |length _ _ - length _ _| = ((Strip.gap _ _).length : ℝ)
      rw [side,side,row_gap,abs_sub_comm]
      rfl
  refine ⟨?_,fun i j => (congrArg₂ cmp (item i) (item j)).trans (row_cmp ..)⟩
  intro p q h
  exact R.layout.injective (Strip.equal.mp ((row_cmp ..).symm.trans (cmp_eq.mpr h)))

theorem midpoint_sq (x y z : V) :
    dist (midpoint ℝ x y) z ^ 2 =
    (1/2 : ℝ)*dist x z^2 + (1/2 : ℝ)*dist y z^2 - (1/4 : ℝ)*dist x y^2 := by
  convert affine_dist_sq (1/2) x y z using 1 <;>
    simp [midpoint_eq_smul_add,smul_add,invOf_eq_inv] <;> norm_num

private theorem step_dist {R : Ruler} {C : Ruler.Change R} {q : Ruler.Request R}
    (ok : R.Correct q C) {f : C.next.Point → V} {g : C.next.Point → W}
    (rf : Realizes C.next.stage f) (rg : Realizes C.next.stage g) {k : ℝ} (pos : 0 < k)
    (old : ∀ i j, dist (g (C.old i)) (g (C.old j)) = k * dist (f (C.old i)) (f (C.old j))) :
    ∀ i j, dist (g i) (g j) = k * dist (f i) (f j) := by
  let Good (p : R.Point) := dist (g C.mark) (g (C.old p)) = k * dist (f C.mark) (f (C.old p))
  have unit {s : Side C.next.Point} (tie : C.next.stage.read s C.next.unit = .eq) :
      length g s = k * length f s := by
    rw [cmp_eq.mp ((rg.sides _ _).trans tie),cmp_eq.mp ((rf.sides _ _).trans tie),C.sameUnit]
    exact old _ _
  have extend (endpt : R.Point) (near : Good endpt)
      (bt : ∀ p, endpt ≠ p → Between C.next.stage C.mark (C.old endpt) (C.old p)) :
      ∀ p, Good p := by
    intro p
    by_cases h : endpt = p
    · exact h ▸ near
    have x := rf.between (bt p h)
    have y := rg.between (bt p h)
    unfold Good at *; rw [← x,← y,near,old,mul_add]
  have mark (p : R.Point) : Good p := by
    cases q with
    | left =>
      obtain ⟨_,_,⟨ne,tie⟩,bt⟩ := ok
      exact extend _ (unit (s := ⟨_,_,ne⟩) tie) bt p
    | right =>
      obtain ⟨_,_,⟨ne,tie⟩,bt⟩ := ok
      have u := unit (s := ⟨_,_,ne⟩) tie
      change dist _ _ = k * dist _ _ at u
      exact extend _ (by simpa only [Good,dist_comm (g C.mark),dist_comm (f C.mark)] using u)
        (fun i h => (bt i h.symm).reverse) p
    | bisect a b ab =>
      have m := ok.2.2
      unfold Good
      rw [rg.mid m,rf.mid m]
      apply (sq_eq_sq₀ dist_nonneg (mul_nonneg pos.le dist_nonneg)).mp
      rw [mul_pow, midpoint_sq,midpoint_sq,old,old,old]; ring
  intro i j
  rcases C.covers i with ⟨p,rfl⟩ | rfl <;> rcases C.covers j with ⟨q,rfl⟩ | rfl
  · exact old p q
  · simpa only [Good,dist_comm (g C.mark),dist_comm (f C.mark)] using mark p
  · exact mark q
  · simp

theorem ruler_dist {R : Ruler} (built : Constructed R) {k : ℝ} (pos : 0 < k)
    (f : R.Point → V) (g : R.Point → W) (rf : Realizes R.stage f) (rg : Realizes R.stage g)
    (unit : length g R.unit = k * length f R.unit) :
    ∀ i j, dist (g i) (g j) = k * dist (f i) (f j) := by
  induction built with
  | first =>
    change FirstFrame.Point → V at f
    change FirstFrame.Point → W at g
    have m := FirstFrame.midpoint
    have eqf := cmp_eq.mp ((rf.sides _ _).trans m.equalParts)
    have eqg := cmp_eq.mp ((rg.sides _ _).trans m.equalParts)
    have xf := rf.between m.toBetween
    have xg := rg.between m.toBetween
    open FirstFrame in
      change dist (g a) (g b) = k * dist (f a) (f b) at unit
    dsimp only [length] at eqf eqg
    have mark (p : FirstFrame.Point) : p = FirstFrame.a ∨ p = FirstFrame.b ∨ p = FirstFrame.c := by
      repeat' first | exact .inl rfl | exact .inr (.inl rfl) | exact .inr (.inr rfl) | cases ‹Option _› | cases ‹Empty›
    have bc : dist (g FirstFrame.b) (g FirstFrame.c) = k * dist (f FirstFrame.b) (f FirstFrame.c) :=
      eqg.symm.trans (unit.trans (congrArg (k * ·) eqf))
    have ac : dist (g FirstFrame.a) (g FirstFrame.c) = k * dist (f FirstFrame.a) (f FirstFrame.c) := by
      rw [← xg,← xf,unit,bc,mul_add]
    have rev {i j} (h : dist (g i) (g j) = k * dist (f i) (f j)) :
        dist (g j) (g i) = k * dist (f j) (f i) := by rw [dist_comm, h,dist_comm]
    intro i j
    rcases mark i with hi | hi | hi <;> rcases mark j with hj | hj | hj <;> subst i <;> subst j <;>
      first | exact unit | exact bc | exact ac | exact rev unit | exact rev bc | exact rev ac | simp
  | step prior q ih =>
    let C := (_root_.ScaleneSpace.Ruler.perform _ q).val
    apply step_dist (C := C) (q := q) (Ruler.perform _ q).property rf rg pos
    apply ih (f ∘ C.old) (g ∘ C.old) (rf.restrict (inj := fun {_ _} h => C.injective h) C.preserves) (rg.restrict (inj := fun {_ _} h => C.injective h) C.preserves)
    rw [C.sameUnit] at unit; exact unit

theorem ruler_unique {R : Ruler} (built : Constructed R) (f : R.Point → V) (g : R.Point → W)
    (rf : Realizes R.stage f) (rg : Realizes R.stage g) : Equivalent f g := by
  have fp : 0 < length f R.unit := dist_pos.mpr (rf.injective.ne R.unit.distinct)
  have gp : 0 < length g R.unit := dist_pos.mpr (rg.injective.ne R.unit.distinct)
  let k := length g R.unit / length f R.unit
  have pos : 0 < k := div_pos gp fp
  exact equivalent_of_dist pos (ruler_dist built pos f g rf rg (div_mul_cancel₀ _ fp.ne').symm)

theorem ruler_fixes_shape {R : Ruler} (built : Constructed R) : FixesShape R.stage (coordinate R) :=
  ⟨ruler_exists R,fun _ _ _ g r => ruler_unique built _ g (ruler_exists R) r⟩

/-- The affine span is the line through two distinct marks, in any ambient dimension. -/
theorem ruler_dimension (R : Ruler) (f : R.Point → V) (r : Realizes R.stage f) :
    f R.left ≠ f R.right ∧ affineSpan ℝ (Set.range f) = line[ℝ,f R.left,f R.right] := by
  have distinct : R.left ≠ R.right := by
    intro eq
    have all (p : R.Point) : p = R.left := by
      by_contra h
      have small := R.after_left (Ne.symm h)
      have large := (Strip.flip (R.layout.address R.left) (R.layout.address p)).trans
        (congrArg Ordering.swap small)
      exact R.bound p (eq ▸ large)
    exact R.unit.distinct ((all _).trans (all _).symm)
  refine ⟨r.injective.ne distinct,le_antisymm (affineSpan_le.mpr ?_) (affineSpan_mono ℝ ?_)⟩
  · rintro _ ⟨p,rfl⟩
    by_cases l : p = R.left
    · subst p; exact left_mem_affineSpan_pair ..
    by_cases h : p = R.right
    · subst p; exact right_mem_affineSpan_pair ..
    exact (dist_add_dist_eq_iff.mp (r.between (R.layout.between_of_before
      (R.after_left (Ne.symm l)) (R.before_right h)))).mem_affineSpan
  · intro x hx
    rcases Set.mem_insert_iff.mp hx with rfl | h
    · exact ⟨_,rfl⟩
    · exact ⟨_,(Set.mem_singleton_iff.mp h).symm⟩

end ScaleneSpace.External
