import RelationalSpace.Breakpoints.OrderTransport
import RelationalSpace.Constructible.EuclideanPlane
import Mathlib.Analysis.Convex.StrictConvexBetween
import Mathlib.Analysis.InnerProductSpace.Convex

/-! Balls are evaluated over the least generated domain. A witness outside a
singleton is either an existing endpoint or a point of one finite intersection. -/

namespace RelationalSpace.Intersections

theorem generated_closed (seeds : Set (Pair ℝ)) : Closed (generated seeds) := by
  intro l k hl hk ok x hitL hitK S contains closed
  have enlarge (m : Locus (Pair ℝ)) (h : Supported (generated seeds) m) : Supported S m := by
    have sub : generated seeds ⊆ S := fun _ h => h S contains closed
    cases m with
    | line _ _ => exact ⟨sub h.1,sub h.2⟩
    | circle _ _ _ => exact ⟨sub h.1,sub h.2.1,sub h.2.2⟩
  exact closed l k (enlarge l hl) (enlarge k hk) ok x hitL hitK

def directedPoint (a c : Pair ℝ) (t : ℝ) := along a (diff c a) t

theorem euclidean_directed (a c : Pair ℝ) (t : ℝ) :
    euclidean (directedPoint a c t) = AffineMap.lineMap (euclidean a) (euclidean c) t := by
  rw [AffineMap.lineMap_apply_module]
  ext i
  fin_cases i <;> simp [euclidean, directedPoint, along, diff] <;> ring

/-- The mathematical interpretation of the order on the generated domain. -/
noncomputable def domainComparison (S : Set (Pair ℝ)) : Comparison S :=
  Comparison.ofMeasure (fun p : S × S => dist (euclidean p.1) (euclidean p.2))
    (fun _ _ => dist_comm _ _) (by simp) (by
      intro a b ne
      simpa using dist_pos.mpr (fun eq => ne (Subtype.ext (euclidean_injective eq))))

theorem domain_ball {S : Set (Pair ℝ)} (a b x : S) :
    x ∈ (domainComparison S).ball a b ↔ dist (euclidean a) (euclidean x) ≤ dist (euclidean a) (euclidean b) := by
  change (domainComparison S).Le _ _ ↔ _
  rw [Comparison.le_iff]
  exact not_lt

theorem domain_congruent {S : Set (Pair ℝ)} (a b c d : S) :
    (domainComparison S).Congruent (a,b) (c,d) ↔
      dist (euclidean a) (euclidean b) = dist (euclidean c) (euclidean d) := by
  change (¬ _ < _) ∧ (¬ _ < _) ↔ _
  simp only [not_lt, le_antisymm_iff, and_comm]

theorem Frame.agrees_on_domain {M : Type} (s : Frame M) {S : Set (Pair ℝ)} (within : s.domain ⊆ S) :
    (domainComparison S).PreservesRanking (comparison s.interp s.catalog s.unique)
      (fun p => ⟨s.pos p, within ⟨p,rfl⟩⟩) := by
  intro a b c d
  exact (s.less_iff_dist (a,b) (c,d)).symm

/-- A line and a circle at its origin supply the forward ray witness for
any previously constructed radius. -/
theorem transport_mem {S : Set (Pair ℝ)} (closed : Closed S) (a c u v : S) (hne : a ≠ c) :
    directedPoint a c (dist (euclidean u) (euclidean v) / dist (euclidean a) (euclidean c)) ∈ S := by
  let D := dist (euclidean a) (euclidean c)
  let r := dist (euclidean u) (euclidean v)
  have hD : 0 < D := dist_pos.mpr (fun eq => hne (Subtype.ext (euclidean_injective eq)))
  have hr : 0 ≤ r := dist_nonneg
  by_cases uv : u = v
  · subst v
    simp [directedPoint, along, diff]
  · let t := r / D
    let x := directedPoint a c t
    refine closed (.line a c) (.circle a u v) ⟨a.property,c.property⟩
      ⟨a.property,u.property,v.property⟩ ⟨Subtype.coe_ne_coe.mpr hne,Subtype.coe_ne_coe.mpr uv,trivial⟩ x ?_ ?_
    · change det (diff (directedPoint a c t) a) (diff c a) = 0
      dsimp [directedPoint, along, det, diff]
      ring
    · change distanceSq x a = distanceSq u v
      rw [← euclidean_dist_sq, ← euclidean_dist_sq]
      have eq : dist (euclidean x) (euclidean a) = r := by
        rw [show euclidean x = _ from euclidean_directed a c t, dist_lineMap_left,
          Real.norm_eq_abs, abs_of_nonneg (div_nonneg hr hD.le)]
        exact div_mul_cancel₀ _ hD.ne'
      rw [eq]

theorem domain_between_iff {S : Set (Pair ℝ)} (closed : Closed S) (a b c : S) :
    (domainComparison S).Between a b c ↔ Wbtw ℝ (euclidean a) (euclidean b) (euclidean c) := by
  let A := euclidean a
  let B := euclidean b
  let C := euclidean c
  by_cases same : a = c
  · subst c
    rw [Comparison.between_self, wbtw_self_iff]
    exact ⟨fun h => congrArg (fun p : S => euclidean p) h,
      fun h => Subtype.ext (euclidean_injective h)⟩
  have pos : 0 < dist A C := dist_pos.mpr (fun h => same (Subtype.ext (euclidean_injective h)))
  constructor
  · intro between
    by_cases far : dist A C ≤ dist A B
    · have eq := ((domainComparison S).between_iff.mp between) c ((domain_ball a b c).mpr far)
        ((domainComparison S).center_mem c b)
      rw [← eq]
      exact right_mem_affineSegment _ _ _
    · let t := dist A B / dist A C
      have nonneg : 0 ≤ t := div_nonneg dist_nonneg pos.le
      have le : t ≤ 1 := (div_le_one pos).mpr (le_of_not_ge far)
      let x : S := ⟨_,transport_mem closed a c a b same⟩
      have onLine : euclidean x = AffineMap.lineMap A C t := euclidean_directed a c t
      have scale : t * dist A C = dist A B := div_mul_cancel₀ _ pos.ne'
      have ax : dist A (euclidean x) = dist A B := by
        rw [onLine, dist_left_lineMap, Real.norm_eq_abs, abs_of_nonneg nonneg, scale]
      have cx : dist C (euclidean x) ≤ dist C B := by
        rw [onLine, dist_right_lineMap, Real.norm_eq_abs, abs_of_nonneg (sub_nonneg.mpr le),
          sub_mul, one_mul, scale, dist_comm C B]
        linarith only [dist_triangle A B C]
      have eq := ((domainComparison S).between_iff.mp between) x ((domain_ball a b x).mpr ax.le)
        ((domain_ball c b x).mpr cx)
      exact ⟨t,⟨nonneg,le⟩,onLine.symm.trans (congrArg (fun p : S => euclidean p) eq)⟩
  · rintro ⟨t, ht, eq⟩
    apply (domainComparison S).between_iff.mpr
    intro x hx hy
    have ax := (domain_ball a b x).mp hx
    have xc := (domain_ball c b x).mp hy
    change AffineMap.lineMap A C t = B at eq
    have ab : dist A B = t * dist A C := by
      rw [← eq, dist_left_lineMap, Real.norm_eq_abs, abs_of_nonneg ht.1]
    have bc : dist B C = (1-t) * dist A C := by
      rw [← eq, dist_lineMap_right, Real.norm_eq_abs, abs_of_nonneg (sub_nonneg.mpr ht.2)]
    change dist A (euclidean x) ≤ dist A B at ax
    change dist C (euclidean x) ≤ dist C B at xc
    rw [dist_comm C _, dist_comm C B] at xc
    have tri := dist_triangle A (euclidean x) C
    rw [ab] at ax
    rw [bc] at xc
    have equ := eq_lineMap_of_dist_eq_mul_of_dist_eq_mul
      (show dist A (euclidean x) = t * dist A C by linarith)
      (show dist (euclidean x) C = (1-t) * dist A C by linarith)
    exact Subtype.ext (euclidean_injective (equ.trans eq))

theorem ray_iff {S : Set (Pair ℝ)} (closed : Closed S) {a c : S} (hne : a ≠ c) (x : S) :
    ((domainComparison S).Between a x c ∨ (domainComparison S).Between a c x) ↔
      ∃ t : ℝ, 0 ≤ t ∧ euclidean x = AffineMap.lineMap (euclidean a) (euclidean c) t := by
  rw [domain_between_iff closed, domain_between_iff closed]
  constructor
  · rintro (⟨t,ht,eq⟩ | second)
    · exact ⟨t,ht.1,eq.symm⟩
    · obtain ⟨t,ht,eq⟩ := second.right_mem_image_Ici_of_left_ne
        (fun e => hne (Subtype.ext (euclidean_injective e)))
      exact ⟨t,zero_le_one.trans ht,eq.symm⟩
  · rintro ⟨t,ht,eq⟩
    by_cases before : t ≤ 1
    · exact Or.inl ⟨t,⟨ht,before⟩,eq.symm⟩
    · exact Or.inr (wbtw_iff_left_eq_or_right_mem_image_Ici.mpr
        (Or.inr ⟨t,(le_of_not_ge before),eq.symm⟩))

/-- Proposition 2, including existence and uniqueness of its transport point
on every nondegenerate ray in the generated plane. -/
theorem order_transport_existsUnique {S : Set (Pair ℝ)} (closed : Closed S)
    (a b c d : S) (hne : c ≠ d) :
    let D := domainComparison S
    ∃! x : S, D.Congruent (a,b) (c,x) ∧ (D.Between c x d ∨ D.Between c d x) ∧
      (D.lt (a,b) (c,d) ↔ D.Between c x d ∧ x ≠ d) := by
  let p := euclidean c
  let q := euclidean d
  let r := dist (euclidean a) (euclidean b)
  have positive : 0 < dist p q := dist_pos.mpr (fun e => hne (Subtype.ext (euclidean_injective e)))
  let t := r / dist p q
  have ht : 0 ≤ t := div_nonneg dist_nonneg positive.le
  let x : S := ⟨directedPoint c d t,transport_mem closed c d a b hne⟩
  have onLine : euclidean x = AffineMap.lineMap p q t := euclidean_directed c d t
  have ray := (ray_iff closed hne x).mpr ⟨t,ht,onLine⟩
  have congruent : (domainComparison S).Congruent (a,b) (c,x) := by
    apply (domain_congruent _ _ _ _).mpr
    change r = dist p (euclidean x)
    rw [onLine, dist_left_lineMap, Real.norm_eq_abs, abs_of_nonneg ht]
    exact (div_mul_cancel₀ _ positive.ne').symm
  refine ⟨x,⟨congruent,ray,(domainComparison S).order_transport congruent ray⟩,?_⟩
  rintro y ⟨same,onRay,_⟩
  obtain ⟨u,hu,ey⟩ := (ray_iff closed hne y).mp onRay
  have value := (domain_congruent _ _ _ _).mp same
  change r = dist p (euclidean y) at value
  rw [ey, dist_left_lineMap, Real.norm_eq_abs, abs_of_nonneg hu] at value
  have ut : u = t := (eq_div_iff positive.ne').mpr value.symm
  exact Subtype.ext (euclidean_injective (ey.trans (ut ▸ onLine.symm)))

end RelationalSpace.Intersections
