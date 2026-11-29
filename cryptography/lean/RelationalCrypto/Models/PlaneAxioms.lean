import RelationalCrypto.Models.PlaneConstructions
import Mathlib.Analysis.Normed.Module.Connected

/-! The elementary Euclidean rules of §4.3 on the observer's closed domain. -/
namespace RelationalCrypto.Intersections
variable {S : Set (Pair ℝ)}

private theorem between_parameter (closed : Closed S) {a b c : S} :
    (domainComparison S).Between a b c ↔
      ∃ t ∈ Set.Icc (0:ℝ) 1, directedPoint a c t = b.val := by
  rw [domain_between_iff closed]
  constructor
  · rintro ⟨t,ht,h⟩
    exact ⟨t,ht,euclidean_injective ((euclidean_directed a c t).trans h)⟩
  · rintro ⟨t,ht,h⟩
    exact ⟨t,ht,(euclidean_directed a c t).symm.trans (congrArg euclidean h)⟩

/-- The two equilateral tips define the perpendicular bisector as a constructible line. -/
theorem bisector_line {a b x : Pair ℝ} :
    Incident (.line (secondTip a b) (firstTip a b)) x ↔ distanceSq x a = distanceSq x b := by
  change det _ _ = 0 ↔ _
  rw [← sub_eq_zero (a := distanceSq x a)]
  have eq : det (diff x (secondTip a b)) (diff (firstTip a b) (secondTip a b)) =
      distanceSq x a - distanceSq x b := by
    dsimp [firstTip,secondTip,det,diff,distanceSq,form]; ring
  rw [eq]

theorem upper_dimension (closed : Closed S) {a b : S} (ab : a ≠ b) (p q r : S)
    (pTie : (domainComparison S).Congruent (p,a) (p,b))
    (qTie : (domainComparison S).Congruent (q,a) (q,b))
    (rTie : (domainComparison S).Congruent (r,a) (r,b)) : r ∈ domainLine p q := by
  by_cases same : p = q
  · subst q; exact Or.inl ((domainComparison S).between_left _ _)
  have ne := Subtype.coe_ne_coe.mpr ab
  obtain ⟨h₁,h₂⟩ := tips_mem closed a.property b.property ne
  let c : S := ⟨secondTip a b,h₂⟩
  let d : S := ⟨firstTip a b,h₁⟩
  have cd : c ≠ d := by
    intro eq
    have detZero : det (diff b a) (diff d c) = 0 := by rw [eq]; simp [det,diff]
    have identity : det (diff b a) (diff d c) = 2 * form (diff b a) := by
      dsimp [c,d,firstTip,secondTip,det,diff,form]; ring
    exact (mul_pos (by norm_num) (dir_pos ne)).ne' (identity.symm.trans detZero)
  have onLine (x : S) (tie : (domainComparison S).Congruent (x,a) (x,b)) : x ∈ domainLine c d := by
    apply (domainLine_iff_incident closed cd _).mpr
    apply bisector_line.mpr
    rw [← euclidean_dist_sq,← euclidean_dist_sq,(domain_congruent ..).mp tie]
  have left : p ∈ domainLine p q := Or.inr (Or.inr ((domainComparison S).between_left _ _))
  have right : q ∈ domainLine p q := Or.inl ((domainComparison S).between_right _ _)
  rw [line_eq_of_two_points closed same cd same ⟨left,onLine _ pTie⟩ ⟨right,onLine _ qTie⟩]
  exact onLine _ rTie

theorem lower_dimension (closed : Closed S) {a b : S} (ab : a ≠ b) :
    ∃ c : S, c ∉ domainLine a b := by
  have ne := Subtype.coe_ne_coe.mpr ab
  refine ⟨⟨_,(tips_mem closed a.property b.property ne).1⟩,?_⟩
  rw [domainLine_iff_incident closed ab]
  change det (diff (firstTip a b) a) (diff b a) ≠ 0
  rw [direction_swap,neg_ne_zero]
  exact tip_off_line ne

private theorem distance_on_extension (a b p : Pair ℝ) (t : ℝ) :
    distanceSq (directedPoint a b t) p =
      (1-t)*distanceSq a p + t*distanceSq b p - t*(1-t)*distanceSq a b := by
  dsimp [distanceSq,directedPoint,along,diff,form]; ring

/-- The five-segment congruence rule uses the common extension parameter
determined by the first two segment lengths. -/
theorem five_segment (closed : Closed S) {a b c d a' b' c' d' : S} (ab : a ≠ b)
    (abc : (domainComparison S).Between a b c) (abc' : (domainComparison S).Between a' b' c')
    (base : (domainComparison S).Congruent (a,b) (a',b'))
    (extension : (domainComparison S).Congruent (b,c) (b',c'))
    (first : (domainComparison S).Congruent (a,d) (a',d'))
    (second : (domainComparison S).Congruent (b,d) (b',d')) :
    (domainComparison S).Congruent (c,d) (c',d') := by
  have lengths := (domain_congruent ..).mp base
  have pos : 0 < dist (euclidean a) (euclidean b) :=
    dist_pos.mpr (euclidean_injective.ne (Subtype.coe_ne_coe.mpr ab))
  have ab' : a' ≠ b' := fun eq => by rw [eq,dist_self] at lengths; exact pos.ne' lengths
  obtain ⟨t,ht,h⟩ := (ray_iff closed ab c).mp (Or.inr abc)
  obtain ⟨r,hr,h'⟩ := (ray_iff closed ab' c').mp (Or.inr abc')
  have outer := dist_add_dist_eq_iff.mpr ((domain_between_iff closed ..).mp abc)
  rw [lengths,(domain_congruent ..).mp extension,dist_add_dist_eq_iff.mpr ((domain_between_iff closed ..).mp abc')] at outer
  have same : t = r := by
    rw [h,h',dist_left_lineMap,dist_left_lineMap,Real.norm_eq_abs,Real.norm_eq_abs,
      abs_of_nonneg ht,abs_of_nonneg hr,← lengths] at outer
    exact mul_right_cancel₀ pos.ne' outer.symm
  have sq {i j k l : S} (tie : (domainComparison S).Congruent (i,j) (k,l)) :
      distanceSq i j = distanceSq k l := by rw [← euclidean_dist_sq,← euclidean_dist_sq,(domain_congruent ..).mp tie]
  apply (domain_congruent ..).mpr
  apply (sq_eq_sq₀ dist_nonneg dist_nonneg).mp
  rw [euclidean_dist_sq,euclidean_dist_sq,
    euclidean_injective (h.trans (euclidean_directed a b t).symm),
    euclidean_injective (h'.trans (euclidean_directed a' b' r).symm),
    distance_on_extension,distance_on_extension,same,sq first,sq second,sq base]

/-- Inner Pasch, including coincident vertices and collinear configurations.
The intersection parameter is obtained in the field of positions already
reachable on a constructed base. -/
theorem inner_pasch (closed : Closed S) {a b c p q : S}
    (hp : (domainComparison S).Between a p c) (hq : (domainComparison S).Between b q c) :
    ∃ x : S, (domainComparison S).Between p x b ∧ (domainComparison S).Between q x a := by
  by_cases ac : a = c
  · subst c
    have eq := (domainComparison S).between_self.mp hp
    subst p
    exact ⟨a,(domainComparison S).between_left _ _,(domainComparison S).between_right _ _⟩
  by_cases bc : b = c
  · subst c
    have eq := (domainComparison S).between_self.mp hq
    subst q
    exact ⟨b,(domainComparison S).between_right _ _,(domainComparison S).between_left _ _⟩
  obtain ⟨t,ht,pt⟩ := (between_parameter closed).mp hp
  obtain ⟨r,hr,qr⟩ := (between_parameter closed).mp hq
  let K := parameterField closed a.property c.property (Subtype.coe_ne_coe.mpr ac)
  have tk : t ∈ K := by change directedPoint a c t ∈ S; rw [pt]; exact p.property
  have rk : r ∈ K := transfer_parameter closed b.property c.property a.property c.property
    (Subtype.coe_ne_coe.mpr bc) r (qr ▸ q.property)
  let den := t + r * (1-t)
  by_cases zero : den = 0
  · have t0 : t = 0 := le_antisymm (by linarith only [zero, mul_nonneg hr.1 (sub_nonneg.mpr ht.2)]) ht.1
    have r0 : r = 0 := by simpa [den,t0] using zero
    have ap : a = p := Subtype.ext (by simpa [t0,directedPoint,along] using pt)
    have bq : b = q := Subtype.ext (by simpa [r0,directedPoint,along] using qr)
    subst p; subst q
    exact ⟨a,(domainComparison S).between_left _ _,(domainComparison S).between_right _ _⟩
  have positive : 0 < den := lt_of_le_of_ne (add_nonneg ht.1 (mul_nonneg hr.1 (sub_nonneg.mpr ht.2))) (Ne.symm zero)
  let s := t*(1-r)/den
  let k := r*(1-t)/den
  have sk : s ∈ K := K.div_mem (K.mul_mem tk (K.sub_mem K.one_mem rk))
    (K.add_mem tk (K.mul_mem rk (K.sub_mem K.one_mem tk)))
  let x : S := ⟨directedPoint p b s,transfer_parameter closed a.property c.property p.property b.property
    (Subtype.coe_ne_coe.mpr ac) s sk⟩
  have hs : s ∈ Set.Icc (0:ℝ) 1 := ⟨div_nonneg (mul_nonneg ht.1 (sub_nonneg.mpr hr.2)) positive.le,
    (div_le_one positive).mpr (by dsimp [den]; linarith only [hr.1])⟩
  have hk : k ∈ Set.Icc (0:ℝ) 1 := ⟨div_nonneg (mul_nonneg hr.1 (sub_nonneg.mpr ht.2)) positive.le,
    (div_le_one positive).mpr (by dsimp [den]; linarith only [ht.1])⟩
  refine ⟨x,(between_parameter closed).mpr ⟨s,hs,rfl⟩,(between_parameter closed).mpr ⟨k,hk,?_⟩⟩
  change directedPoint q a k = directedPoint p b s
  rw [← qr,← pt]
  ext <;> dsimp [directedPoint,along,diff,k,s] <;> field_simp [zero] <;> dsimp [den] <;> ring

/-- Tarski's segment-construction rule includes a coincident initial pair. In
that case the two distinct seed points supply a direction. -/
theorem segment_construction (closed : Closed S) {f g : S} (fg : f ≠ g) (a b c d : S) :
    ∃ x : S, (domainComparison S).Between a b x ∧ (domainComparison S).Congruent (b,x) (c,d) := by
  by_cases cd : c = d
  · subst d
    exact ⟨b,(domainComparison S).between_right _ _,(domainComparison S).diagonal _ _⟩
  by_cases ab : a = b
  · subst a
    obtain ⟨u,bu⟩ : ∃ u : S, b ≠ u := by
      by_cases eq : b = f
      · exact ⟨g,eq ▸ fg⟩
      · exact ⟨f,eq⟩
    obtain ⟨x,⟨tie,_,_⟩,_⟩ := order_transport_existsUnique closed c d b u bu
    exact ⟨x,(domainComparison S).between_left _ _,(domainComparison S).congruent_equivalence.symm tie⟩
  · let u : S := ⟨_, reflect_mem closed a.property b.property⟩
    have bu : b ≠ u := by
      intro eq
      have coords := congrArg Subtype.val eq
      apply ab
      apply Subtype.ext
      apply Prod.ext <;> [have h := congrArg Prod.fst coords; have h := congrArg Prod.snd coords] <;>
        dsimp [u,directedPoint,along,diff] at h ⊢ <;> linarith
    obtain ⟨x,⟨tie,hx,_⟩,_⟩ := order_transport_existsUnique closed c d b u bu
    obtain ⟨t,ht,h⟩ := (ray_iff closed bu x).mp hx
    have pos := euclidean_injective (h.trans (euclidean_directed b u t).symm)
    have extended : x.val = directedPoint a b (1+t) := by
      rw [pos]; ext <;> dsimp [u,directedPoint,along,diff] <;> ring
    refine ⟨x,(between_parameter closed).mpr ⟨(1+t)⁻¹,⟨inv_nonneg.mpr (by linarith),
      (inv_le_one₀ (by linarith : 0 < 1+t)).mpr (by linarith)⟩,?_⟩,
      (domainComparison S).congruent_equivalence.symm tie⟩
    rw [extended]
    ext <;> dsimp [directedPoint,along,diff] <;> field_simp [show 1+t ≠ 0 by linarith] <;> ring

private theorem euclidean_surjective : Function.Surjective euclidean := by
  intro z
  refine ⟨(z 0 - z 1 / Real.sqrt 3, 2 * z 1 / Real.sqrt 3),?_⟩
  ext i
  fin_cases i <;> simp [euclidean] <;> field_simp
  ring

private theorem incident_circle_iff (o u v x : Pair ℝ) :
    Incident (.circle o u v) x ↔ dist (euclidean x) (euclidean o) = dist (euclidean u) (euclidean v) := by
  change distanceSq _ _ = distanceSq _ _ ↔ _
  rw [← euclidean_dist_sq,← euclidean_dist_sq,sq_eq_sq₀ dist_nonneg dist_nonneg]

private theorem lt_dist (a b c d : S) : (domainComparison S).lt (a,b) (c,d) ↔
    dist (euclidean a) (euclidean b) < dist (euclidean c) (euclidean d) := Iff.rfl

/-- The crossing of a segment belongs to the segment in the constructible
domain. The two given witnesses may be anywhere on that segment. -/
theorem segment_circle_crossing (closed : Closed S) {a b o u v p q : S}
    (hp : (domainComparison S).Between a p b) (hq : (domainComparison S).Between a q b)
    (inside : (domainComparison S).lt (p,o) (u,v)) (outside : (domainComparison S).lt (u,v) (q,o)) :
    ∃ x : S, (domainComparison S).Between a x b ∧ (domainComparison S).Congruent (x,o) (u,v) := by
  have hin := (lt_dist ..).mp inside
  have hout := (lt_dist ..).mp outside
  have points : p ≠ q := fun eq => hin.not_gt (eq ▸ hout)
  have ab : a ≠ b := by
    rintro rfl
    exact points (((domainComparison S).between_self.mp hp).trans ((domainComparison S).between_self.mp hq).symm)
  have uv : u ≠ v := fun eq => by rw [eq,dist_self] at hin; exact hin.not_ge dist_nonneg
  have onSeg {z : S} (h : (domainComparison S).Between a z b) :
      euclidean z ∈ segment ℝ (euclidean a) (euclidean b) :=
    mem_segment_iff_wbtw.mpr ((domain_between_iff closed ..).mp h)
  obtain ⟨z,hz,atCircle⟩ := (convex_segment (euclidean a) (euclidean b)).isPreconnected.intermediate_value
    (onSeg hp) (onSeg hq) (continuous_id.dist (continuous_const (y := euclidean o))).continuousOn ⟨hin.le,hout.le⟩
  obtain ⟨t,ht,eq⟩ := mem_segment_iff_wbtw.mp hz
  let x := directedPoint a b t
  have atX : euclidean x = z := (euclidean_directed a b t).trans eq
  have circle : Incident (.circle o u v) x := (incident_circle_iff ..).mpr (atX ▸ atCircle)
  have held := closed (.line a b) (.circle o u v) ⟨a.property,b.property⟩ ⟨o.property,u.property,v.property⟩
    ⟨Subtype.coe_ne_coe.mpr ab,Subtype.coe_ne_coe.mpr uv,trivial⟩ x
    (show Incident (.line a b) x by dsimp [x,Incident,det,directedPoint,diff,along]; ring) circle
  exact ⟨⟨x,held⟩,(between_parameter closed).mpr ⟨t,ht,rfl⟩,(domain_congruent ..).mpr ((incident_circle_iff ..).mp circle)⟩

theorem circle_circle_crossing (closed : Closed S) {a b c o u v p q : S}
    (bc : b ≠ c) (hp : (domainComparison S).Congruent (p,a) (b,c))
    (hq : (domainComparison S).Congruent (q,a) (b,c))
    (inside : (domainComparison S).lt (p,o) (u,v)) (outside : (domainComparison S).lt (u,v) (q,o)) :
    ∃ x : S, (domainComparison S).Congruent (x,a) (b,c) ∧ (domainComparison S).Congruent (x,o) (u,v) := by
  have hin := (lt_dist ..).mp inside
  have hout := (lt_dist ..).mp outside
  have pOn := (domain_congruent ..).mp hp
  have qOn := (domain_congruent ..).mp hq
  have uv : u ≠ v := fun eq => by rw [eq,dist_self] at hin; exact hin.not_ge dist_nonneg
  have centers : o ≠ a := by
    rintro rfl
    rw [pOn] at hin
    rw [qOn] at hout
    exact hin.not_gt hout
  have dim : 1 < Module.rank ℝ EPlane := Module.one_lt_rank_of_one_lt_finrank (by rw [finrank_euclideanSpace_fin]; decide)
  have sphere := isPreconnected_sphere dim (euclidean a) (dist (euclidean b) (euclidean c))
  obtain ⟨z,hz,atCircle⟩ := sphere.intermediate_value (Metric.mem_sphere.mpr pOn) (Metric.mem_sphere.mpr qOn)
    (continuous_id.dist (continuous_const (y := euclidean o))).continuousOn ⟨hin.le,hout.le⟩
  obtain ⟨x,rfl⟩ := euclidean_surjective z
  have first := (incident_circle_iff ..).mpr (Metric.mem_sphere.mp hz)
  have second := (incident_circle_iff ..).mpr atCircle
  have held := closed (.circle a b c) (.circle o u v) ⟨a.property,b.property,c.property⟩ ⟨o.property,u.property,v.property⟩
    ⟨Subtype.coe_ne_coe.mpr bc,Subtype.coe_ne_coe.mpr uv,Or.inl (Subtype.coe_ne_coe.mpr centers)⟩ x first second
  exact ⟨⟨x,held⟩,(domain_congruent ..).mpr (Metric.mem_sphere.mp hz),(domain_congruent ..).mpr atCircle⟩

end RelationalCrypto.Intersections
