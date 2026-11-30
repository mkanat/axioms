import RelationalSpace.Constructible.IncidenceTests
import RelationalSpace.Constructible.PlaneBetweenness

namespace RelationalSpace.Intersections

open QuadraticTower
variable {C M : Type} {A : Arithmetic C} (I : Interpretation A)

private theorem coordinate_between (a b c : Pair ℝ) :
    (det (diff b a) (diff c a) = 0 ∧
      distanceSq a b ≤ distanceSq a c) ∧ distanceSq c b ≤ distanceSq a c ↔
      Wbtw ℝ (euclidean a) (euclidean b) (euclidean c) := by
  by_cases same : a = c
  · subst c
    simp only [wbtw_self_iff, ← euclidean_dist_sq, dist_self,
      ne_eq, OfNat.ofNat_ne_zero, not_false_eq_true, zero_pow, sq_nonpos_iff,
      dist_eq_zero, euclidean_injective.eq_iff]
    constructor
    · rintro ⟨⟨_,eq⟩,_⟩; exact eq.symm
    · rintro rfl; simp [det, diff]
  · have pos : 0 < dist (euclidean a) (euclidean c) := dist_pos.mpr (euclidean_injective.ne same)
    have direction : diff c a ≠ (0,0) := fun h => same ((diff_zero_iff _ _).mp h).symm
    rw [line_param direction]
    simp only [← euclidean_dist_sq, sq_le_sq₀ dist_nonneg dist_nonneg]
    constructor
    · rintro ⟨⟨⟨t,rfl⟩,left⟩,right⟩
      have mapped := euclidean_directed a c t
      change euclidean (along a (diff c a) t) = _ at mapped
      rw [mapped, dist_left_lineMap, Real.norm_eq_abs] at left
      rw [mapped, dist_right_lineMap, Real.norm_eq_abs] at right
      have hi := (mul_le_iff_le_one_left pos).mp left
      have lo := (mul_le_iff_le_one_left pos).mp right
      exact ⟨t,⟨by linarith [(abs_le.mp lo).2], (abs_le.mp hi).2⟩,mapped.symm⟩
    · rintro ⟨t,ht,eq⟩
      have atPoint := euclidean_injective ((euclidean_directed a c t).trans eq)
      refine ⟨⟨⟨t,atPoint.symm⟩,?_⟩,?_⟩
      · rw [← eq, dist_left_lineMap, Real.norm_eq_abs, abs_of_nonneg ht.1]
        exact mul_le_of_le_one_left pos.le ht.2
      · rw [← eq, dist_right_lineMap, Real.norm_eq_abs, abs_of_nonneg (sub_nonneg.mpr ht.2)]
        exact mul_le_of_le_one_left pos.le (by linarith [ht.1])

theorem between_spec (a b c : Pair C) : between A a b c = true ↔
    Wbtw ℝ (euclidean (coords I a)) (euclidean (coords I b)) (euclidean (coords I c)) := by
  rw [← coordinate_between]
  simp only [between, Bool.and_eq_true, Bool.not_eq_true', Bool.eq_false_iff, ne_eq,
    nonzero_iff I, not_ne_iff, I.pos, wedge_val, coords_delta, sub, I.add, I.neg,
    ← sub_eq_add_neg, separation_val, not_lt, sub_nonpos]

def Frame.asGenerated {M : Type} (s : Frame M) (p : s.Point) : generated s.domain :=
  ⟨s.pos p, fun _ contains _ => contains ⟨p,rfl⟩⟩

theorem Frame.between_decides {M : Type} (s : Frame M) (a b c : s.Point) :
    between s.ops (s.catalog.address a) (s.catalog.address b) (s.catalog.address c) = true ↔
      (domainComparison (generated s.domain)).Between (s.asGenerated a) (s.asGenerated b) (s.asGenerated c) := by
  rw [between_spec s.interp, domain_between_iff (generated_closed s.domain)]
  rfl

/-- Output interpretation for the two computational branches. Both refer to an
actual creation in the current catalog or in the verified intersection stage. -/
def TransportPoint (s : Frame M) (a c u v : s.Point) : TransportResult s.ops s.catalog → Prop
  | .existing p => p = a ∧ u = v
  | .intersection out p => construct s.ops s.catalog (.line a c) (.circle a u v) = some out ∧
      ∃ hr : 0 < s.interp.val out.radicand,
      let x := coords (adjoinValues out.radicand s.interp hr) (out.placed.stage.address p)
      dist (euclidean (s.pos a)) (euclidean x) = dist (euclidean (s.pos u)) (euclidean (s.pos v)) ∧
      (Wbtw ℝ (euclidean (s.pos a)) (euclidean x) (euclidean (s.pos c)) ∨
       Wbtw ℝ (euclidean (s.pos a)) (euclidean (s.pos c)) (euclidean x))

theorem Frame.transport_spec (s : Frame M) (a c u v : s.Point) (hne : a ≠ c) :
    ∃ result, transport s.ops s.catalog a c u v = some result ∧ TransportPoint s a c u v result := by
  have ac : s.pos a ≠ s.pos c := fun e => hne (s.unique e)
  have apart : same s.ops (s.catalog.address a) (s.catalog.address c) = false :=
    Bool.eq_false_iff.mpr (fun h => ac ((same_iff s.interp _ _).mp h))
  by_cases uv : u = v
  · subst v
    have self := (same_iff s.interp (s.catalog.address u) _).mpr rfl
    exact ⟨.existing a,by simp [transport,apart,self],rfl,rfl⟩
  · have diffUV : s.pos u ≠ s.pos v := fun e => uv (s.unique e)
    have apartUV : same s.ops (s.catalog.address u) (s.catalog.address v) = false :=
      Bool.eq_false_iff.mpr (fun h => diffUV ((same_iff s.interp _ _).mp h))
    obtain ⟨i,hl,hk⟩ := (s.can_step (.line a c) (.circle a u v)).mpr ⟨ac,diffUV,trivial⟩
    have happened := i.performed
    rw [hl,hk] at happened
    let S := generated s.domain
    let D := domainComparison S
    let old := s.asGenerated
    let forward (x : Pair ℝ) := Wbtw ℝ (euclidean (s.pos a)) (euclidean x) (euclidean (s.pos c)) ∨
      Wbtw ℝ (euclidean (s.pos a)) (euclidean (s.pos c)) (euclidean x)
    have test (p : i.next.Point) : i.out.forward s.ops a c p = true ↔ forward (i.next.pos p) := by
      change (between i.next.ops _ _ _ || between i.next.ops _ _ _) = true ↔ _
      rw [Bool.or_eq_true]
      refine (or_congr (between_spec i.next.interp _ _ _)
        (between_spec i.next.interp _ _ _)).trans ?_
      change (Wbtw ℝ (euclidean (i.next.pos (i.out.placed.old a))) (euclidean (i.next.pos p))
        (euclidean (i.next.pos (i.out.placed.old c))) ∨ Wbtw ℝ (euclidean (i.next.pos (i.out.placed.old a)))
        (euclidean (i.next.pos (i.out.placed.old c))) (euclidean (i.next.pos p))) ↔ _
      rw [i.old_pos a,i.old_pos c]
    have listed (x : Pair ℝ) :
        (det (diff x (s.pos a)) (diff (s.pos c) (s.pos a)) = 0 ∧
          distanceSq x (s.pos a) = distanceSq (s.pos u) (s.pos v)) ↔
        x ∈ i.out.placed.points.map i.next.pos := by
      have all := (construct_spec s.interp s.catalog i.left i.right s.unique i.out i.performed).choose_spec.2.2 x
      change (Incident (i.left.map s.pos) x ∧ Incident (i.right.map s.pos) x) ↔ x ∈ i.out.placed.points.map i.next.pos at all
      rw [hl,hk] at all
      exact all
    have onRay {x : S} : (D.Between (old a) x (old c) ∨ D.Between (old a) (old c) x) ↔ forward x := by
      rw [domain_between_iff (generated_closed _), domain_between_iff (generated_closed _)]
      rfl
    have ac' : old a ≠ old c := fun e => ac (congrArg Subtype.val e)
    obtain ⟨x,⟨congruent,ray,_⟩,_⟩ := order_transport_existsUnique (generated_closed s.domain)
      (old u) (old v) (old a) (old c) ac'
    have radius := (domain_congruent _ _ _ _).mp congruent
    have rad : distanceSq x (s.pos a) = distanceSq (s.pos u) (s.pos v) := by
      rw [← euclidean_dist_sq, ← euclidean_dist_sq, dist_comm]
      exact congrArg (· ^ 2) radius.symm
    obtain ⟨t,_,atX⟩ := (ray_iff (generated_closed s.domain) ac' x).mp ray
    have onLine : x.val = directedPoint (s.pos a) (s.pos c) t :=
      euclidean_injective (atX.trans (euclidean_directed _ _ _).symm)
    have detZero : det (diff x (s.pos a)) (diff (s.pos c) (s.pos a)) = 0 := by
      rw [onLine]; dsimp [det, diff, directedPoint, along]; ring
    obtain ⟨w,mem,wpos⟩ := List.mem_map.mp ((listed x).mp ⟨detZero,rad⟩)
    have yes := (test w).mpr (wpos ▸ onRay.mp ray)
    cases pick : i.out.placed.points.find? (i.out.forward s.ops a c) with
    | none => exact ((List.find?_eq_none.mp pick w mem) yes).elim
    | some p =>
      refine ⟨.intersection i.out p,by simp [transport,apart,apartUV,happened,pick],?_⟩
      have hr := (construct_spec s.interp _ _ _ s.unique i.out happened).choose
      refine ⟨happened,hr,?_,(test p).mp (List.find?_some pick)⟩
      have hit := ((listed (i.next.pos p)).mpr (List.mem_map.mpr ⟨p,List.mem_of_find?_eq_some pick,rfl⟩)).2
      rw [← euclidean_dist_sq, ← euclidean_dist_sq, dist_comm] at hit
      exact (sq_eq_sq₀ dist_nonneg dist_nonneg).mp hit

theorem scaleFactor_val (o u v : Pair C) (different : coords I u ≠ coords I o) (t : ℝ)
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

theorem parallel_spec (a b c d : Pair C) :
    parallel A a b c d = true ↔ det (diff (coords I b) (coords I a)) (diff (coords I d) (coords I c)) = 0 := by
  rw [parallel, Bool.not_eq_true', Bool.eq_false_iff, ne_eq, nonzero_iff I, not_ne_iff, wedge_val,
    coords_delta, coords_delta]

end RelationalSpace.Intersections
