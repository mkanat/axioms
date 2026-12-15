import ReasonComputer.Line

/-! Recover the record from comparisons on anonymous individuals. -/
noncomputable section
namespace ReasonComputer
open ReasonSpace.Paper.Display ReasonComputation

def Weak (w : Tape) (f : ℝ → ℝ) :=
  ∀ i ∈ marks w, ∀ j ∈ marks w, ∀ k ∈ marks w,
    dist i j ≤ dist i k ↔ dist (f i) (f j) ≤ dist (f i) (f k)

theorem isolated (w : Tape) :
    ∃ p ∈ marks w, p < tip w ∧ (∀ z ∈ marks w, z ≠ tip w → z ≤ p) ∧
      ∃ q ∈ marks w, q < p ∧ p-q < tip w-p := by
  cases w with
  | nil =>
    refine ⟨10,(base []).2.2.2.2,by norm_num [tip],?_,5,(base []).2.2.2.1,
      by norm_num,by norm_num [tip]⟩
    intro z hz ne
    simp [marks] at hz
    rcases hz with rfl|rfl|rfl|rfl|rfl|rfl|rfl|rfl <;> norm_num [tip] at *
  | cons a w =>
    refine ⟨tip w,List.mem_cons_of_mem _ (last w),grows a w,?_,10,
      (base _).2.2.2.2,by linarith [big w],by rw [tip]; linarith [key_range a]⟩
    exact fun _ h ne => (bounds ((List.mem_cons.mp h).resolve_left ne)).2

theorem orientation {w v : Tape} {f : ℝ → ℝ} (weak : Weak w f)
    (into : ∀ i ∈ marks w, f i ∈ marks v)
    (onto : ∀ j ∈ marks v, ∃ i ∈ marks w, f i = j) : f 0 = 0 := by
  have a := (base w).1
  have b := (base w).2.1
  have far (z) (hz : z ∈ marks v) :
      dist (f (tip w)) z ≤ dist (f (tip w)) (f 0) := by
    obtain ⟨i,hi,rfl⟩ := onto z hz
    apply (weak _ (last w) _ hi _ a).mp
    rw [Real.dist_eq,Real.dist_eq,abs_of_nonneg (sub_nonneg.mpr (bounds hi).2),
      sub_zero,abs_of_nonneg (nonneg (last w))]
    linarith [nonneg hi]
  have near (z) (hz : z ∈ marks v) (ne : z ≠ f 0) :
      dist (f 0) (f 1) ≤ dist (f 0) z := by
    obtain ⟨i,hi,rfl⟩ := onto z hz
    apply (weak _ a _ b _ hi).mp
    rcases (bounds hi).1 with rfl|rfl|g
    · exact (ne rfl).elim
    · exact le_rfl
    · simp only [Real.dist_eq,zero_sub,abs_neg,abs_one]
      exact (by linarith : 1 ≤ i).trans (le_abs_self i)
  have back (z) (hz : z ∈ marks v) (ne : z ≠ f 1) :
      dist (f 1) (f 0) ≤ dist (f 1) z := by
    obtain ⟨i,hi,rfl⟩ := onto z hz
    apply (weak _ b _ a _ hi).mp
    rcases (bounds hi).1 with rfl|rfl|g
    · exact le_rfl
    · exact (ne rfl).elim
    · simp only [Real.dist_eq,sub_zero,abs_one]
      linarith [neg_le_abs (1-i)]
  have endpt : f 0 = 0 ∨ f 0 = tip v := by
    have left := far 0 (base v).1
    have right := far _ (last v)
    rw [Real.dist_eq,Real.dist_eq] at left right
    rcases le_total (f 0) (f (tip w)) with h|h
    · rw [abs_of_nonneg (sub_nonneg.mpr h)] at left
      left; linarith [nonneg (into _ a),le_abs_self (f (tip w)-0)]
    · rw [abs_of_nonpos (sub_nonpos.mpr h)] at right
      right; linarith [(bounds (into _ a)).2,neg_le_abs (f (tip w)-tip v)]
  refine endpt.resolve_right fun he => ?_
  have diff : f 1 ≠ f 0 := by
    intro eq
    have bad := (weak _ a _ b _ a).mpr (by rw [eq])
    norm_num at bad
  obtain ⟨p,hp,lt,prev,q,hq,sm,g⟩ := isolated v
  have le := prev _ (into _ b) (he ▸ diff)
  have n := near p hp (he.symm ▸ lt.ne : p ≠ f 0)
  rw [he,Real.dist_eq,Real.dist_eq,abs_of_nonneg (sub_nonneg.mpr (le.trans lt.le)),
    abs_of_nonneg (sub_nonneg.mpr lt.le)] at n
  have eq : f 1 = p := by linarith
  have m := back q hq (by rw [eq]; exact sm.ne)
  rw [he,eq,Real.dist_eq,Real.dist_eq,abs_of_nonpos (sub_nonpos.mpr lt.le),
    abs_of_nonneg (sub_nonneg.mpr sm.le)] at m
  linarith

theorem ordered {w v : Tape} {f : ℝ → ℝ} (weak : Weak w f)
    (into : ∀ i ∈ marks w, f i ∈ marks v)
    (onto : ∀ j ∈ marks v, ∃ i ∈ marks w, f i = j) :
    (marks w).map f = marks v := by
  have zero := orientation weak into onto
  have order : ((marks w).map f).Pairwise (· > ·) := by
    apply List.pairwise_map.mpr
    refine (sorted w).imp_of_mem ?_
    intro a b ha hb lt
    have test := weak _ (base w).1 _ ha _ hb
    simp only [zero,Real.dist_eq,zero_sub,abs_neg,abs_of_nonneg (nonneg ha),
      abs_of_nonneg (nonneg hb),abs_of_nonneg (nonneg (into a ha)),
      abs_of_nonneg (nonneg (into b hb))] at test
    exact lt_of_not_ge (fun h => lt.not_ge (test.mpr h))
  apply List.Perm.eq_of_pairwise (fun _ _ _ _ g h => (g.not_ge h.le).elim) order (sorted v)
  rw [List.perm_ext_iff_of_nodup order.nodup (sorted v).nodup]
  intro j
  rw [List.mem_map]
  exact ⟨by rintro ⟨i,h,rfl⟩; exact into i h,onto j⟩

theorem fixed {f : ℝ → ℝ} {xs : List ℝ} (h : xs.map f = xs) :
    ∀ i ∈ xs, f i = i := by
  induction xs with
  | nil => simp
  | cons x xs ih =>
    simp only [List.map_cons,List.cons.injEq] at h
    intro i hi
    rcases List.mem_cons.mp hi with rfl|m
    · exact h.1
    · exact ih h.2 i m

theorem size (w : Tape) : (marks w).length = w.length + 8 := by
  induction w with
  | nil => rfl
  | cons a w ih => rw [marks,List.length_cons,ih,List.length_cons]

theorem recover {w v : Tape} {f : ℝ → ℝ} (weak : Weak w f)
    (eq : (marks w).map f = marks v) : w = v := by
  have len := congrArg List.length eq
  simp only [List.length_map,size,Nat.add_right_cancel_iff] at len
  induction w generalizing v with
  | nil => exact (List.eq_nil_of_length_eq_zero len.symm).symm
  | cons a w ih =>
    cases v with
    | nil => simp at len
    | cons b v =>
      rw [marks,marks,List.map_cons,List.cons.injEq] at eq
      have sub : Weak w f := fun _ i _ j _ k =>
        weak _ (List.mem_cons_of_mem _ i) _ (List.mem_cons_of_mem _ j) _ (List.mem_cons_of_mem _ k)
      have tail := ih sub eq.2 (by simpa using len)
      subst v
      have mid := last w
      have left := present a w
      have right := last (a :: w)
      have m : dist (tip w) (key a) = dist (tip w) (tip (a::w)) := by
        rw [Real.dist_eq,Real.dist_eq,tip,show tip w - (2 * tip w - key a) = -(tip w-key a)
          by ring, abs_neg]
      have same := le_antisymm
        ((weak _ (List.mem_cons_of_mem _ mid) _ (List.mem_cons_of_mem _ left) _ right).mp m.le)
        ((weak _ (List.mem_cons_of_mem _ mid) _ right _ (List.mem_cons_of_mem _ left)).mp m.ge)
      rw [fixed eq.2 _ mid,fixed eq.2 _ left,eq.1,Real.dist_eq,Real.dist_eq,
        abs_of_nonneg (by linarith [big w,key_range a]),
        abs_of_nonpos (sub_nonpos.mpr (grows b w).le),tip] at same
      exact congrArg (· :: w) (keys (by linarith))

/-- Equality of every answer about individuals suffices. Neither names
nor a distinguished direction or unit are supplied. -/
theorem positions {d e : Board} {w v : Tape} (h : Prints d w) (g : Prints e v)
    (r : d.labels ≃ e.labels) (obs : ∀ i j k, comparePoints d.decisions i j k ↔
      comparePoints e.decisions (r i) (r j) (r k)) :
    w = v ∧ ∀ i, d.drawing i = e.drawing (r i) := by
  obtain ⟨a,_⟩ := (h 0).mpr (base w).1
  let : Nonempty d.labels := ⟨a⟩
  let f := fun x => e.drawing (r (Function.invFun d.drawing x))
  have atPoint (i) : f (d.drawing i) = e.drawing (r i) := by
    simp [f,Function.leftInverse_invFun d.verifies.1 i]
  have weak : Weak w f := by
    intro i hi j hj k hk
    obtain ⟨x,rfl⟩ := (h i).mpr hi
    obtain ⟨y,rfl⟩ := (h j).mpr hj
    obtain ⟨z,rfl⟩ := (h k).mpr hk
    rw [atPoint,atPoint,atPoint,← compare_correct d.verifies,← compare_correct e.verifies]
    exact obs x y z
  suffices eq : (marks w).map f = marks v by
    have same := recover weak eq
    subst v
    refine ⟨rfl,fun i => ?_⟩
    exact (fixed eq _ ((h _).mp ⟨i,rfl⟩)).symm.trans (atPoint i)
  refine ordered weak ?_ ?_
  · intro i hi
    obtain ⟨x,rfl⟩ := (h i).mpr hi
    exact (g _).mp ⟨r x,(atPoint x).symm⟩
  · intro j hj
    obtain ⟨y,rfl⟩ := (g j).mpr hj
    obtain ⟨x,rfl⟩ := r.surjective y
    exact ⟨_,(h _).mp ⟨x,rfl⟩,atPoint x⟩

theorem anonymous {d e : Board} {w v : Tape} (h : Prints d w) (g : Prints e v)
    (r : d.labels ≃ e.labels) (obs : ∀ i j k, comparePoints d.decisions i j k ↔
      comparePoints e.decisions (r i) (r j) (r k)) : w = v :=
  (positions h g r obs).1

theorem unique {d : Board} {w v : Tape} (h : Prints d w) (g : Prints d v) : w = v :=
  anonymous h g (Equiv.refl _) (fun _ _ _ => Iff.rfl)

end ReasonComputer
