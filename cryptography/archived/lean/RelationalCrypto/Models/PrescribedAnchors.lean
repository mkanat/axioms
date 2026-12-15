import RelationalCrypto.Models.RealizedCircleChain

/-! A public sequence of rational anchors whose prefix inverses have a
uniform angular Lipschitz bound. Error here means separation of exact states. -/
open RelationalSpace
namespace RelationalCrypto.AngularSwing
open Real Intersections CircleCipher
noncomputable section

private theorem small_shift {r : ℝ} (hr : 0 ≤ r) (small : r ≤ 1/8) :
    LipschitzWith ⟨4*r,by positivity⟩ (shift r 0) := by
  have derivative (x : ℝ) : ∃ d, HasDerivAt (shift r 0) d x ∧ |d| ≤ 4*r := by
    let z := openingCos r 0 x
    have between := openingCos_bounds hr (lt_of_le_of_lt small (by norm_num)) 0 x
    have lo : -(3/4:ℝ) ≤ z := by
      dsimp [z,openingCos]; nlinarith [mul_le_mul_of_nonneg_left (neg_one_le_cos (x-0)) hr,
        mul_nonneg hr (sub_nonneg.mpr small)]
    have hi : z ≤ 3/4 := by
      dsimp [z,openingCos]; nlinarith [mul_le_mul_of_nonneg_left (cos_le_one (x-0)) hr,sq_nonneg r]
    have rad : 1/2 ≤ sqrt (1-z^2) := by
      apply Real.le_sqrt_of_sq_le
      nlinarith only [mul_nonneg (sub_nonneg.mpr hi) (sub_nonneg.mpr lo)]
    have den : 0 < sqrt (1-z^2) := by linarith
    have dz : HasDerivAt (openingCos r 0) (-r*sin x) x := by
      change HasDerivAt (fun y => (1-r^2)/2 + r*cos (y-0)) (-r*sin x) x
      simpa only [sub_zero,mul_neg,neg_mul] using ((hasDerivAt_cos x).const_mul r).const_add ((1-r^2)/2)
    have df := ((hasDerivAt_arccos between.1.ne' between.2.ne).comp x dz).const_mul 2
    refine ⟨2*r*sin x/sqrt (1-z^2),?_,?_⟩
    · change HasDerivAt (shift r 0) (2 * (-(1 / sqrt (1-z^2)) * (-r*sin x))) x at df
      convert df using 1; ring
    · rw [abs_div,abs_of_pos den,div_le_iff₀ den,abs_mul,abs_of_nonneg (by positivity : 0 ≤ 2*r)]
      nlinarith only [mul_le_mul_of_nonneg_left (abs_sin_le_one x) (show 0 ≤ 2*r by positivity),
        mul_le_mul_of_nonneg_left rad (show 0 ≤ 4*r by positivity)]
  apply lipschitzWith_of_nnNorm_deriv_le
  · exact fun x => (derivative x).choose_spec.1.differentiableAt
  · intro x
    obtain ⟨_,h,le⟩ := derivative x
    rw [h.deriv]; exact_mod_cast le

private theorem inverse_step {r : ℝ} (hr : 0 ≤ r) (small : r ≤ 1/8) (p q : Torus) :
    dist p q ≤ (1+4*r)*dist (displacement (phaseShift r 0) p) (displacement (phaseShift r 0) q) := by
  let f := phaseShift r 0
  let d := dist (displacement f p) (displacement f q)
  have driver : dist p.1 q.1 ≤ d := le_max_right _ _
  have target : dist (p.2+(f p.1 : Angle)) (q.2+(f q.1 : Angle)) ≤ d := le_max_left _ _
  let t := q.1.toReal
  let h := (p.1-q.1).toReal
  have rep : ((t+h:ℝ):Angle) = p.1 := by simp [t,h,Angle.coe_add]
  have lip := (small_shift hr small).dist_le_mul (t+h) t
  rw [← phaseShift_coe,← phaseShift_coe,rep,Angle.coe_toReal] at lip
  have diff : |f p.1-f q.1| ≤ (4*r)*dist p.1 q.1 := by
    change |f p.1-f q.1| ≤ 4*r*|(t+h)-t| at lip
    simpa only [add_sub_cancel_left,dist_eq_norm,angle_norm,h] using lip
  have tri := dist_sub_sub_le (p.2+(f p.1 : Angle)) (f p.1 : Angle) (q.2+(f q.1 : Angle)) (f q.1 : Angle)
  simp only [add_sub_cancel_right] at tri
  have extra := (coe_dist_le (f p.1) (f q.1)).trans
    (diff.trans (mul_le_mul_of_nonneg_left driver (by positivity)))
  change dist p q ≤ (1+4*r)*d
  rw [Prod.dist_eq,max_le_iff]
  constructor
  · nlinarith only [driver,mul_nonneg hr (show 0 ≤ d from dist_nonneg)]
  · linarith only [tri,target,extra]

def prescribedRadius (j : ℕ) : ℚ := (1/2:ℚ)^j/16

private theorem prescribed_range (j : ℕ) : 0 < (prescribedRadius j : ℝ) ∧ (prescribedRadius j : ℝ) ≤ 1/8 := by
  have le := pow_le_one₀ (by norm_num : (0:ℝ) ≤ 1/2) (by norm_num : (1/2:ℝ) ≤ 1) (n := j)
  simp only [prescribedRadius,Rat.cast_div,Rat.cast_one,Rat.cast_ofNat,Rat.cast_pow]
  exact ⟨by positivity,by linarith⟩

def prescribedKeys (n : ℕ) := rayKeys prescribedRadius
  (fun j => ⟨(prescribed_range j).1,lt_of_le_of_lt (prescribed_range j).2 (by norm_num)⟩) n

/-- The same sequence works for every pair. At every depth at least half its
initial maximum angular separation survives. -/
theorem prescribed_separation (p q : Torus) (n : ℕ) :
    dist p q ≤ 2 * dist (forward (prescribedKeys n) p) (forward (prescribedKeys n) q) := by
  let e (n : ℕ) := dist (forward (prescribedKeys n) p) (forward (prescribedKeys n) q)
  have bound (j : ℕ) : dist p q ≤ (2-(1/2:ℝ)^j)*e j := by
    induction j with
    | zero => norm_num [e,prescribedKeys,rayKeys,forward,steps]
    | succ j ih =>
      have step := inverse_step (prescribed_range j).1.le (prescribed_range j).2
        (forward (prescribedKeys j) p) (forward (prescribedKeys j) q)
      have advance (p : Torus) : forward (prescribedKeys (j+1)) p =
          displacement (phaseShift (prescribedRadius j) 0) (forward (prescribedKeys j) p) := by
        simp [prescribedKeys,rayKeys,forward,steps,List.range_succ,DiskAnchor.angle]
      have next : e j ≤ (1+4*(prescribedRadius j:ℝ))*e (j+1) := by simpa only [e,advance] using step
      let t := (1/2:ℝ)^j
      have tl : t ≤ 1 := pow_le_one₀ (by norm_num) (by norm_num)
      have tp : 0 ≤ t := by dsimp [t]; positivity
      have rad : (prescribedRadius j : ℝ) = t/16 := by simp [t,prescribedRadius]
      calc
        dist p q ≤ (2-t)*e j := ih
        _ ≤ (2-t)*((1+4*(prescribedRadius j:ℝ))*e (j+1)) := mul_le_mul_of_nonneg_left next (by linarith)
        _ ≤ (2-(1/2:ℝ)^(j+1))*e (j+1) := by
          rw [← mul_assoc,rad,pow_succ]
          apply mul_le_mul_of_nonneg_right _ dist_nonneg
          change (2-t)*(1+4*(t/16)) ≤ 2-t*(1/2)
          nlinarith [sq_nonneg t]
  exact (bound n).trans (mul_le_mul_of_nonneg_right (by linarith [show 0 ≤ (1/2:ℝ)^n by positivity]) dist_nonneg)

/-- A positive physical chord lower bound for each fixed pair at all depths. -/
theorem prescribed_chord_margin (p q : Torus) (ne : p ≠ q) {R : ℝ} (radius : 0 < R) :
    ∃ δ : ℝ, 0 < δ ∧ ∀ n, δ ≤ chord R (forward (prescribedKeys n) p) (forward (prescribedKeys n) q) := by
  have max_angle (x y : Torus) : dist x y ≤ π := by
    rw [Prod.dist_eq]
    exact max_le (angle_dist_le ..) (angle_dist_le ..)
  have gap := dist_pos.mpr ne
  have hp := max_angle p q
  refine ⟨2*R*sin (dist p q/4),mul_pos (by positivity) (sin_pos_of_pos_of_lt_pi (by linarith) (by linarith [pi_pos])),?_⟩
  intro n
  apply mul_le_mul_of_nonneg_left _ (by positivity)
  apply sin_le_sin_of_le_of_le_pi_div_two
  · linarith [pi_pos]
  · linarith [max_angle (forward (prescribedKeys n) p) (forward (prescribedKeys n) q)]
  · linarith [prescribed_separation p q n]

theorem prescribed_realizes (setup : Set (Pair ℝ)) (a b : Circle (generated (Frame.seed.domain ∪ setup)))
    (ab : a.radiusSq = b.radiusSq) (n : ℕ) :
    ∃ c d e, Realizes (generated_closed _) a b c d (prescribedKeys n) e := by
  obtain ⟨K,roots,domain,_⟩ := generated_coordinate_field setup
  apply realized_of_mem _ a b ab
  intro k hk c _
  obtain ⟨j,_,rfl⟩ := List.mem_map.mp hk
  apply position_mem roots domain c <;> simp [DiskAnchor.point,complexPolar]

end
end RelationalCrypto.AngularSwing
