import RelationalCrypto.Models.RealizedCircleChain

/-! Constructible probes and fixed-depth certificates for Form III. The model
metric is the maximum of the two chord lengths in the shared frame. -/
open RelationalSpace
namespace RelationalCrypto.AngularSwing
open Real Intersections CircleCipher ChordSwing
noncomputable section

/-- An arbitrarily close *distinct constructible* point at every public circle
point. Rational parameters give an exact turn in the equilateral coordinate field. -/
theorem nearby_boundary (setup : Set (Pair ℝ)) (c : Circle (generated (Frame.seed.domain ∪ setup)))
    (z : c.Boundary) {ε : ℝ} (positive : 0 < ε) :
    ∃ w : c.Boundary, w ≠ z ∧ dist (euclidean w.val) (euclidean z.val) < ε := by
  let u (t : ℝ) := (1-3*t^2)/(1+3*t^2)
  let v (t : ℝ) := 2*t/(1+3*t^2)
  let point (t : ℝ) := applyTurn c.center z.val (u t) (v t)
  have den (t : ℝ) : 0 < 1+3*t^2 := by positivity
  have unit (t : ℝ) : (u t)^2+3*(v t)^2=1 := by
    dsimp [u,v]; field_simp [(den t).ne']; ring
  have zero : point 0 = z.val.val := by ext <;> simp [point,u,v,applyTurn,diff]
  have cont : Continuous (fun t => distanceSq (point t) z.val) := by
    dsimp [point,u,v,distanceSq,form,applyTurn,diff]; fun_prop (disch := first | exact fun x => (den x).ne' | exact (den _).ne')
  have start : distanceSq (point 0) z.val < ε^2 := by rw [zero]; simpa [distanceSq,form,diff] using sq_pos_of_pos positive
  obtain ⟨η,hη,inside⟩ := Metric.mem_nhds_iff.mp (cont.continuousAt.tendsto.eventually_lt_const start)
  obtain ⟨q,hq,small⟩ := exists_rat_btwn hη
  obtain ⟨K,_,domain,_⟩ := generated_coordinate_field setup
  have qc := SubfieldClass.ratCast_mem K q
  obtain ⟨ox,oy⟩ := (show c.center.val ∈ Set.prod (K : Set ℝ) K from domain ▸ c.center.property)
  obtain ⟨zx,zy⟩ := (show z.val.val ∈ Set.prod (K : Set ℝ) K from domain ▸ z.val.property)
  have um : u q ∈ K := K.div_mem (K.sub_mem K.one_mem (K.mul_mem (natCast_mem K 3) (K.pow_mem qc 2)))
    (K.add_mem K.one_mem (K.mul_mem (natCast_mem K 3) (K.pow_mem qc 2)))
  have vm : v q ∈ K := K.div_mem (K.mul_mem (natCast_mem K 2) qc)
    (K.add_mem K.one_mem (K.mul_mem (natCast_mem K 3) (K.pow_mem qc 2)))
  have member : point q ∈ generated (Frame.seed.domain ∪ setup) := by
    rw [domain]
    exact ⟨K.sub_mem (K.add_mem ox (K.mul_mem um (K.sub_mem zx ox))) (K.mul_mem vm
        (K.add_mem (K.sub_mem zx ox) (K.mul_mem (natCast_mem K 2) (K.sub_mem zy oy)))),
      K.add_mem (K.add_mem oy (K.mul_mem um (K.sub_mem zy oy))) (K.mul_mem vm
        (K.add_mem (K.mul_mem (natCast_mem K 2) (K.sub_mem zx ox)) (K.sub_mem zy oy)))⟩
  let w : c.Boundary := ⟨⟨point q,member⟩,by dsimp only [point]; rw [radius_turn,unit,mul_one,z.property]⟩
  refine ⟨w,?_,?_⟩
  · intro eq
    have hit : point q = z.val.val := congrArg (fun p : c.Boundary => p.val.val) eq
    have orient := orientation_turn c.center z.val (u q) (v q)
    change det (diff z.val c.center) (diff (point q) c.center) = _ at orient
    rw [hit,z.property] at orient
    have rad : 0 < c.radiusSq := dir_pos (Subtype.val_injective.ne c.distinct).symm
    have pos : 0 < v q := div_pos (by linarith) (den q)
    simp [det,mul_comm] at orient
    exact orient.elim pos.ne' rad.ne'
  · apply (sq_lt_sq₀ dist_nonneg positive.le).mp
    rw [euclidean_dist_sq]
    exact inside (show (q:ℝ) ∈ Metric.ball 0 η by change |(q:ℝ)-0| < η; rwa [sub_zero,abs_of_pos hq])

variable {S : Set (Pair ℝ)}
def productChord (a b : Circle S) (p q : a.Boundary × b.Boundary) :=
  max (dist (euclidean p.1.val) (euclidean q.1.val)) (dist (euclidean p.2.val) (euclidean q.2.val))

theorem represented_chord (a b : Circle S) {R : ℝ} (positive : 0 ≤ R)
    (ra : a.radiusSq = R^2) (rb : b.radiusSq = R^2) (p q : a.Boundary × b.Boundary) :
    productChord a b p q = chord R (coordinates a b p) (coordinates a b q) := by
  have each (c : Circle S) (hc : c.radiusSq = R^2) (x y : c.Boundary) :
      dist (euclidean x.val) (euclidean y.val) = 2*R*sin (dist (coordinate c x) (coordinate c y)/2) := by
    have rep (v : c.Boundary) : polar c.center c.base (handed c.left) 1 (coordinate c v).toReal = v.val.val := by
      rw [← boundaryPosition_coe,Angle.coe_toReal,coordinate_spec]
    simpa only [rep,Angle.coe_toReal] using polar_chord c.center.val c.base.val (handed_unit c.left) positive
      ((circle_radius c).trans hc) (coordinate c x).toReal (coordinate c y).toReal
  rw [chord_eq_max positive,productChord,each a ra,each b rb]; rfl

private theorem Realizes.output_radii {closed : Closed S} {a b c d ks e} (h : Realizes closed a b c d ks e)
    {r : ℝ} (ra : a.radiusSq = r) (rb : b.radiusSq = r) : c.radiusSq = r ∧ d.radiusSq = r := by
  induction h with
  | done => exact ⟨ra,rb⟩
  | step _ _ _ _ _ ih => exact ih rb ra

theorem Realizes.chord_bounds {closed : Closed S} {a b c d ks e} (h : Realizes closed a b c d ks e)
    {R : ℝ} (positive : 0 ≤ R) (ra : a.radiusSq = R^2) (rb : b.radiusSq = R^2)
    (p q : a.Boundary × b.Boundary) :
    let L := ((factors ks.length).1 : ℝ)
    productChord c d (e p) (e q) ≤ L * productChord a b p q ∧
    productChord a b p q ≤ L * productChord c d (e p) (e q) := by
  have radii := h.output_radii ra rb
  rw [represented_chord a b positive ra rb,represented_chord c d positive radii.1 radii.2,h.forward_spec,h.forward_spec]
  refine ⟨(state_sensitivity ks _ _ positive).2.2.1,?_⟩
  simpa only [backward_forward] using (state_sensitivity ks (forward ks (coordinates a b p))
    (forward ks (coordinates a b q)) positive).2.2.2

/-- Two chosen forward calls, and a certificate about three *hidden* plaintexts
using their ciphertext positions alone. The latter quantifies over every
realizing key of the public depth. -/
theorem Realizes.certificates {closed : Closed S} {a b c d ks e} (h : Realizes closed a b c d ks e)
    {R : ℝ} (positive : 0 < R) (ra : a.radiusSq = R^2) (rb : b.radiusSq = R^2)
    (p q s : a.Boundary × b.Boundary) :
    let L := ((factors ks.length).1 : ℝ)
    (L * productChord a b p q < R → productChord c d (e p) (e q) < R) ∧
    (L^2 * productChord c d (e p) (e q) < productChord c d (e p) (e s) →
      productChord a b p q < productChord a b p s) := by
  intro L
  have pq := h.chord_bounds positive.le ra rb p q
  have ps := h.chord_bounds positive.le ra rb p s
  have pos : 0 < L := by dsimp [L]; exact_mod_cast (lt_of_lt_of_le (factors_pos ks.length).1 (factors_pos ks.length).2)
  refine ⟨fun near => pq.1.trans_lt near,fun observed => ?_⟩
  apply (lt_of_mul_lt_mul_left (a := L) _ pos.le)
  calc
    L * productChord a b p q ≤ L*(L*productChord c d (e p) (e q)) := mul_le_mul_of_nonneg_left pq.2 pos.le
    _ < productChord c d (e p) (e s) := by simpa [pow_two,mul_assoc] using observed
    _ ≤ L * productChord a b p s := ps.1

/-- A fixed minimum plaintext separation restricts the depths at which the
strict ciphertext comparison can certify the ordering. -/
theorem Realizes.certificate_resolution {closed : Closed S} {a b c d ks e} (h : Realizes closed a b c d ks e)
    {R δ : ℝ} (positive : 0 < R) (ra : a.radiusSq = R^2) (rb : b.radiusSq = R^2)
    (p q s : a.Boundary × b.Boundary) (sep : δ ≤ productChord a b p q) :
    let L := ((factors ks.length).1 : ℝ)
    L^2 * productChord c d (e p) (e q) < productChord c d (e p) (e s) → L * δ < 2*R := by
  intro L observed
  have radii := h.output_radii ra rb
  have inverse := (h.chord_bounds positive.le ra rb p q).2
  have nonneg : 0 ≤ L := Nat.cast_nonneg _
  calc
    L*δ ≤ L*(L*productChord c d (e p) (e q)) := mul_le_mul_of_nonneg_left (sep.trans inverse) nonneg
    _ < productChord c d (e p) (e s) := by simpa [pow_two,mul_assoc] using observed
    _ ≤ 2*R := by
      rw [represented_chord c d positive.le radii.1 radii.2,chord]
      exact (mul_le_mul_of_nonneg_left (sin_le_one _) (by positivity)).trans_eq (mul_one _)

theorem fixed_resolution_cutoff (R : ℝ) {δ : ℝ} (positive : 0 < δ) :
    ∃ depth : ℕ, ∀ m ≥ depth, 2*R ≤ (factors m).1 * δ := by
  have grows (m : ℕ) : m ≤ (factors m).1 := by
    induction m with
    | zero => exact Nat.zero_le _
    | succ m ih =>
      have pos := (factors_pos m).1
      simp only [factors]
      omega
  obtain ⟨depth,large⟩ := exists_nat_gt (2*R/δ)
  refine ⟨depth,fun m hm => ?_⟩
  apply (div_le_iff₀ positive).mp
  exact large.le.trans (by exact_mod_cast hm.trans (grows m))

/-- On the actual constructible torus, the same three public positions can
supply the near probe, a falsifying permutation, and a ciphertext triple for
the strict ordinal certificate. -/
theorem public_probes (setup : Set (Pair ℝ)) (a b : Circle (generated (Frame.seed.domain ∪ setup)))
    {R L : ℝ} (radius : 0 < R) (scale : a.radiusSq = R^2) (factor : 1 ≤ L) :
    let d := productChord a b
    ∃ p q s : a.Boundary × b.Boundary, p ≠ q ∧ p ≠ s ∧ q ≠ s ∧
      L*d p q < R ∧ L^2*d p q < d p s ∧
      ∃ f : Equiv.Perm (a.Boundary × b.Boundary), R ≤ d (f p) (f q) := by
  classical
  let base : a.Boundary := ⟨a.base,circle_radius a⟩
  let other : b.Boundary := ⟨b.base,circle_radius b⟩
  let opp := directedPoint a.base a.center 2
  have anti : distanceSq opp a.center = a.radiusSq := by
    dsimp [opp,distanceSq,form,directedPoint,along,diff,Circle.radiusSq]; ring
  let far : a.Boundary := ⟨⟨opp,reflect_mem (generated_closed _) a.base.property a.center.property⟩,anti⟩
  have diam : dist (euclidean base.val) (euclidean far.val) = 2*R := by
    apply (sq_eq_sq₀ dist_nonneg (by positivity)).mp
    rw [euclidean_dist_sq]
    change distanceSq a.base opp = (2*R)^2
    rw [mul_pow,← scale]
    dsimp [opp,Circle.radiusSq,distanceSq,form,directedPoint,along,diff]; ring
  have pos : 0 < L^2 := by positivity
  obtain ⟨near,distinct,small⟩ := nearby_boundary setup a base (div_pos radius pos)
  let p := (base,other)
  let q := (near,other)
  let s := (far,other)
  have big : productChord a b p s = 2*R := by simp [productChord,p,s,diam,radius.le]
  have little : L^2*productChord a b p q < R := by
    rw [dist_comm] at small
    simpa [productChord,p,q,mul_comm] using (lt_div_iff₀ pos).mp small
  have less : L*productChord a b p q < R := by
    apply lt_of_le_of_lt _ little
    apply mul_le_mul_of_nonneg_right _ (le_max_of_le_left dist_nonneg)
    nlinarith [mul_nonneg (sub_nonneg.mpr factor) (le_trans zero_le_one factor)]
  have pq : p ≠ q := fun eq => distinct (congrArg Prod.fst eq).symm
  have ps : p ≠ s := by
    intro eq
    rw [eq] at big
    simp [productChord] at big
    linarith
  have qs : q ≠ s := by
    intro eq
    rw [eq,big] at less
    nlinarith only [less,mul_le_mul_of_nonneg_right factor radius.le,radius]
  refine ⟨p,q,s,pq,ps,qs,less,little.trans_le (big ▸ by linarith),Equiv.swap q s,?_⟩
  rw [Equiv.swap_apply_of_ne_of_ne pq ps,Equiv.swap_apply_left,big]
  linarith

theorem positive_resolution {a b : Circle S} {p q s : a.Boundary × b.Boundary}
    (pq : p ≠ q) (ps : p ≠ s) (qs : q ≠ s) :
    ∃ δ : ℝ, 0 < δ ∧ ∀ ε < δ,
      ε < productChord a b p q ∧ ε < productChord a b p s ∧ ε < productChord a b q s := by
  have pos {x y : a.Boundary × b.Boundary} (ne : x ≠ y) : 0 < productChord a b x y := by
    by_contra! h
    obtain ⟨first,second⟩ := max_le_iff.mp h
    apply ne
    exact Prod.ext (Subtype.ext (Subtype.ext (euclidean_injective (dist_le_zero.mp first))))
      (Subtype.ext (Subtype.ext (euclidean_injective (dist_le_zero.mp second))))
  refine ⟨min (productChord a b p q) (min (productChord a b p s) (productChord a b q s)),
    lt_min (pos pq) (lt_min (pos ps) (pos qs)),?_⟩
  intro ε h
  exact ⟨h.trans_le (min_le_left _ _),(h.trans_le (min_le_right _ _)).trans_le (min_le_left _ _),
    (h.trans_le (min_le_right _ _)).trans_le (min_le_right _ _)⟩

end
end RelationalCrypto.AngularSwing
