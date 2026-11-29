import RelationalCrypto.Models.Proportions

/-! Incidence and parallelism on the points reachable by finite constructions (§4.3). -/
namespace RelationalCrypto.Intersections

variable {S : Set (Pair ℝ)}

/-- The line defined by the three cyclic orders of betweenness in §4.3. -/
def domainLine (a b : S) : Set S :=
  {x | (domainComparison S).Between a b x ∨
       (domainComparison S).Between b x a ∨ (domainComparison S).Between x a b}

def domainParallel (a b c d : S) : Prop :=
  domainLine a b = domainLine c d ∨ Disjoint (domainLine a b) (domainLine c d)

private theorem cyclic (a b c : EPlane) : ({b,c,a} : Set EPlane) = {a,b,c} := by
  ext x
  simp only [Set.mem_insert_iff, Set.mem_singleton_iff]
  tauto

theorem domainLine_iff_collinear (closed : Closed S) (a b x : S) :
    x ∈ domainLine a b ↔ Collinear ℝ ({euclidean a, euclidean b, euclidean x} : Set EPlane) := by
  simp only [domainLine, Set.mem_setOf_eq, domain_between_iff closed]
  constructor
  · rintro (h | h | h)
    · exact h.collinear
    · exact (cyclic (euclidean a) (euclidean b) (euclidean x)) ▸ h.collinear
    · exact (cyclic (euclidean x) (euclidean a) (euclidean b)).symm ▸ h.collinear
  · exact Collinear.wbtw_or_wbtw_or_wbtw

theorem domainLine_iff_incident (closed : Closed S) {a b : S} (ab : a ≠ b) (x : S) :
    x ∈ domainLine a b ↔ Incident (.line a b) x := by
  have distinct := euclidean_injective.ne (Subtype.coe_ne_coe.mpr ab)
  have dir : diff b a ≠ (0,0) := fun eq => ab (Subtype.ext ((diff_zero_iff _ _).mp eq).symm)
  rw [domainLine_iff_collinear closed]
  change _ ↔ det (diff x a) (diff b a) = 0
  rw [line_param dir]
  constructor
  · intro h
    have onLine := h.mem_affineSpan_of_mem_of_ne (by simp : euclidean a ∈ _) (by simp : euclidean b ∈ _)
      (by simp : euclidean x ∈ _) distinct
    obtain ⟨t, ht⟩ := mem_affineSpan_pair_iff_exists_lineMap_eq.mp onLine
    exact ⟨t,(euclidean_injective ((euclidean_directed a b t).trans ht)).symm⟩
  · rintro ⟨t, ht⟩
    have onLine := mem_affineSpan_pair_iff_exists_lineMap_eq.mpr
      ⟨t,(euclidean_directed a b t).symm.trans (congrArg euclidean ht.symm)⟩
    exact (cyclic (euclidean x) (euclidean a) (euclidean b)).symm ▸ collinear_insert_of_mem_affineSpan_pair onLine

theorem direction_swap (v w : Pair ℝ) : det v w = -det w v := by
  dsimp [det]; ring

/-- A nonzero determinant supplies a single common point, in the closed
domain itself. Thus an unseen crossing can be constructed by a finite run. -/
theorem crossing_existsUnique (closed : Closed S) {a b c d : S}
    (ab : a ≠ b) (cd : c ≠ d) (cross : det (diff b a) (diff d c) ≠ 0) :
    ∃! x : S, x ∈ domainLine a b ∧ x ∈ domainLine c d := by
  let v := diff b a
  let w := diff d c
  let t := det (diff c a) w / det v w
  let x := along a v t
  have hv : v ≠ (0,0) := fun eq => ab (Subtype.ext ((diff_zero_iff _ _).mp eq).symm)
  have left : Incident (.line a b) x := (line_param hv _ _).mpr ⟨t,rfl⟩
  have right : Incident (.line c d) x := by
    change det (diff (along a v t) c) w = 0
    rw [det_along, show t * det v w = _ from div_mul_cancel₀ _ cross, sub_self]
  have held := closed (.line a b) (.line c d) ⟨a.property,b.property⟩ ⟨c.property,d.property⟩
    ⟨Subtype.coe_ne_coe.mpr ab,Subtype.coe_ne_coe.mpr cd,Or.inl cross⟩ x left right
  refine ⟨⟨x,held⟩, ⟨(domainLine_iff_incident closed ab _).mpr left,(domainLine_iff_incident closed cd _).mpr right⟩, ?_⟩
  rintro y ⟨hy,hz⟩
  obtain ⟨u,hu⟩ := (line_param hv _ _).mp ((domainLine_iff_incident closed ab _).mp hy)
  have h := (domainLine_iff_incident closed cd _).mp hz
  change det (diff y c) w = 0 at h
  rw [hu,det_along] at h
  exact Subtype.ext (hu.trans (congrArg (along a v) ((eq_div_iff cross).mpr (sub_eq_zero.mp h))))

private theorem line_subset_of_meet (closed : Closed S) {a b c d x : S}
    (ab : a ≠ b) (cd : c ≠ d) (parallel : det (diff b a) (diff d c) = 0)
    (hx : x ∈ domainLine a b) (hx' : x ∈ domainLine c d) : domainLine a b ⊆ domainLine c d := by
  have dir : diff b a ≠ (0,0) := fun eq => ab (Subtype.ext ((diff_zero_iff _ _).mp eq).symm)
  obtain ⟨t,ht⟩ := (line_param dir _ _).mp ((domainLine_iff_incident closed ab _).mp hx)
  have hit := (domainLine_iff_incident closed cd _).mp hx'
  change det (diff x c) (diff d c) = 0 at hit
  rw [ht, det_along, parallel, mul_zero] at hit
  intro y hy
  obtain ⟨u,hu⟩ := (line_param dir _ _).mp ((domainLine_iff_incident closed ab _).mp hy)
  apply (domainLine_iff_incident closed cd _).mpr
  change det (diff y c) (diff d c) = 0
  rwa [hu,det_along,parallel,mul_zero]

theorem domainParallel_iff (closed : Closed S) {a b c d : S} (ab : a ≠ b) (cd : c ≠ d) :
    domainParallel a b c d ↔ det (diff b a) (diff d c) = 0 := by
  constructor
  · intro h
    by_contra cross
    obtain ⟨x,hx,only⟩ := crossing_existsUnique closed ab cd cross
    rcases h with same | disjoint
    · have ends (p : S) (onLine : p ∈ domainLine a b) : p = x := only p ⟨onLine,same ▸ onLine⟩
      have ha : a ∈ domainLine a b := (domainLine_iff_incident closed ab _).mpr (by simp [Incident,det,diff])
      have hb : b ∈ domainLine a b := (domainLine_iff_incident closed ab _).mpr (by simp [Incident,det,diff,mul_comm])
      exact ab ((ends a ha).trans (ends b hb).symm)
    · exact Set.disjoint_left.mp disjoint hx.1 hx.2
  · intro h
    by_cases disjoint : Disjoint (domainLine a b) (domainLine c d)
    · exact Or.inr disjoint
    obtain ⟨x,hx,hy⟩ := Set.not_disjoint_iff.mp disjoint
    have reverse : det (diff d c) (diff b a) = 0 := by rw [direction_swap, h, neg_zero]
    exact Or.inl (Set.Subset.antisymm (line_subset_of_meet closed ab cd h hx hy)
      (line_subset_of_meet closed cd ab reverse hy hx))

private theorem parallel_directions {u v w : Pair ℝ} (hw : w ≠ (0,0))
    (hu : det u w = 0) (hv : det v w = 0) : det u v = 0 := by
  have fromOrigin (p : Pair ℝ) : diff p (0,0) = p := by simp [diff]
  obtain ⟨t,ht⟩ := (line_param hw (0,0) u).mp (by rwa [fromOrigin])
  obtain ⟨r,hr⟩ := (line_param hw (0,0) v).mp (by rwa [fromOrigin])
  rw [ht,hr]
  dsimp [det,along]
  ring

/-- Playfair's uniqueness rule on the generated plane. -/
theorem parallel_through_unique (closed : Closed S) {a b p q r : S}
    (ab : a ≠ b) (pq : p ≠ q) (pr : p ≠ r)
    (first : domainParallel p q a b) (second : domainParallel p r a b) :
    domainLine p q = domainLine p r := by
  have dir : diff b a ≠ (0,0) := fun eq => ab (Subtype.ext ((diff_zero_iff _ _).mp eq).symm)
  have h := parallel_directions dir ((domainParallel_iff closed pq ab).mp first)
    ((domainParallel_iff closed pr ab).mp second)
  have atStart (y : S) (different : p ≠ y) : p ∈ domainLine p y :=
    (domainLine_iff_incident closed different _).mpr (by simp [Incident,det,diff])
  rcases (domainParallel_iff closed pq pr).mpr h with eq | disjoint
  · exact eq
  · exact (Set.disjoint_left.mp disjoint (atStart q pq) (atStart r pr)).elim

/-- Two distinct shared points identify the same whole line. -/
theorem line_eq_of_two_points (closed : Closed S) {a b c d p q : S}
    (ab : a ≠ b) (cd : c ≠ d) (pq : p ≠ q)
    (pOn : p ∈ domainLine a b ∧ p ∈ domainLine c d)
    (qOn : q ∈ domainLine a b ∧ q ∈ domainLine c d) : domainLine a b = domainLine c d := by
  by_cases cross : det (diff b a) (diff d c) = 0
  · rcases (domainParallel_iff closed ab cd).mpr cross with eq | disjoint
    · exact eq
    · exact (Set.disjoint_left.mp disjoint pOn.1 pOn.2).elim
  · obtain ⟨x,_,only⟩ := crossing_existsUnique closed ab cd cross
    exact (pq ((only p pOn).trans (only q qOn).symm)).elim

/-- Run the observer's finite test on the four held creations. -/
theorem Frame.parallel_decides {M : Type} (s : Frame M) {a b c d : s.Point} (ab : a ≠ b) (cd : c ≠ d) :
    parallel s.ops (s.catalog.address a) (s.catalog.address b) (s.catalog.address c) (s.catalog.address d) = true ↔
      domainParallel (s.asGenerated a) (s.asGenerated b) (s.asGenerated c) (s.asGenerated d) := by
  have injective : Function.Injective s.asGenerated := fun _ _ eq => s.unique (congrArg Subtype.val eq)
  exact (parallel_spec s.interp ..).trans (domainParallel_iff (generated_closed s.domain) (injective.ne ab) (injective.ne cd)).symm

end RelationalCrypto.Intersections
