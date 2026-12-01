import RelationalCrypto.Models.CircleCoordinates

/-! The exact one-round angular error at an identical starting state.
Rational anchors on the negative base radius approach the extremum. -/
open RelationalSpace
namespace RelationalCrypto.AngularSwing
open Real Intersections CircleCipher Set
noncomputable section

/-- Starting together makes the entire output error equal to the angular
separation of the two shifts, independent of the starting target position. -/
theorem one_round_state_error (k l : DiskAnchor) (p : Torus) :
    dist (forward [k] p) (forward [l] p) = dist (k.angle p.1 : Angle) (l.angle p.1 : Angle) := by
  simp [forward,steps,displacement,Prod.dist_eq]

theorem one_round_error_le {k l : DiskAnchor} {h : ℝ} (near : dist k.point l.point ≤ h) (x : Angle) :
    dist (k.angle x : Angle) (l.angle x : Angle) ≤ min π (modulus h) :=
  le_min (angle_dist_le ..) ((coe_dist_le ..).trans (DiskAnchor.angle_near near x))

private def phaseOnRadius (r : ℝ) := 4*arcsin ((1+r)/2)
private def angleGap (p : ℝ × ℝ) := dist (phaseOnRadius p.1 : Angle) (phaseOnRadius p.2 : Angle)

private theorem clipped {h : ℝ} (hp : 0 < h) :
    ∃ t, 0 < t ∧ t < 1 ∧ t ≤ h ∧ angleGap (1,1-t) = min π (modulus h) := by
  let cut := 2*(1-cos (π/4))
  have root := sq_sqrt (by norm_num : (0:ℝ) ≤ 2)
  have cutpos : 0 < cut := by dsimp [cut]; rw [cos_pi_div_four]; nlinarith [sqrt_nonneg 2]
  have cutlt : cut < 1 := by dsimp [cut]; rw [cos_pi_div_four]; nlinarith [sqrt_nonneg 2]
  have atcut : modulus cut = π := by
    rw [modulus,show 1-cut/2 = cos (π/4) by dsimp [cut]; ring,arccos_cos (by linarith [pi_pos]) (by linarith [pi_pos])]
    ring
  have mono : Monotone modulus := by
    intro a b le
    exact mul_le_mul_of_nonneg_left (arccos_le_arccos (by linarith : 1-b/2 ≤ 1-a/2)) (by norm_num)
  let t := min h cut
  have clipped_eq : modulus t = min π (modulus h) := by rw [← atcut,min_comm]; exact mono.map_min
  have pos : 0 ≤ modulus t := mul_nonneg (by norm_num) (arccos_nonneg _)
  have short := clipped_eq.trans_le (min_le_left _ _)
  refine ⟨t,lt_min hp cutpos,(min_le_right _ _).trans_lt cutlt,min_le_left _ _,?_⟩
  have diff : phaseOnRadius 1-phaseOnRadius (1-t) = modulus t := by
    dsimp [phaseOnRadius,modulus]
    rw [show ((1:ℝ)+1)/2 = 1 by norm_num,arcsin_one,show (1+(1-t))/2 = 1-t/2 by ring,
      arccos_eq_pi_div_two_sub_arcsin]
    ring
  rw [angleGap,dist_eq_norm,← Angle.coe_sub,diff,angle_norm,
    Angle.abs_toReal_coe_eq_self_iff.mpr ⟨pos,short⟩,clipped_eq]

private def anchor (q : ℚ) (lo : 0 < (q:ℝ)) (hi : (q:ℝ) < 1) : DiskAnchor := ⟨q,π,lo.le,hi⟩

private theorem anchor_point (q : ℚ) (lo hi) : (anchor q lo hi).point = -((q:ℝ):ℂ) := by
  apply Complex.ext <;> simp [anchor,DiskAnchor.point,complexPolar]

private theorem anchor_phase (q : ℚ) (lo hi) : (anchor q lo hi).angle 0 = phaseOnRadius q := by
  have eq := ((anchor q lo hi).opening 0).2
  rw [anchor_point] at eq
  have one : complexPolar 1 0 = 1 := by apply Complex.ext <;> simp [complexPolar]
  have length : dist (1:ℂ) (-((q:ℝ):ℂ)) = 1+(q:ℝ) := by
    rw [dist_eq_norm,sub_neg_eq_add,← Complex.ofReal_one,← Complex.ofReal_add,Complex.norm_real,Real.norm_eq_abs,
      abs_of_pos (by linarith)]
  rw [one,length] at eq
  exact eq

private theorem rational_witness {h b : ℝ} (hp : 0 < h) (below : b < min π (modulus h)) :
    ∃ r s : ℚ, 0 < (s:ℝ) ∧ s < r ∧ (r:ℝ) < 1 ∧ (r:ℝ)-s ≤ h ∧ b < angleGap (r,s) := by
  obtain ⟨t,ht,ht1,hle,gap⟩ := clipped hp
  have cont : Continuous angleGap := by
    have f : Continuous phaseOnRadius := by unfold phaseOnRadius; fun_prop
    exact (Angle.continuous_coe.comp (f.comp continuous_fst)).dist (Angle.continuous_coe.comp (f.comp continuous_snd))
  obtain ⟨ε,he,ball⟩ := Metric.mem_nhds_iff.mp (cont.continuousAt.tendsto.eventually_const_lt (gap ▸ below))
  obtain ⟨r,rl,rh⟩ := exists_rat_btwn (max_lt (by linarith : 1-ε < 1) (by linarith : 1-t/2 < 1))
  obtain ⟨s,sl,sh⟩ := exists_rat_btwn (lt_min (by linarith : 1-t < 1-t+ε) (by linarith : 1-t < 1-t/2))
  have lt : (s:ℝ) < r := (sh.trans_le (min_le_right _ _)).trans ((le_max_right _ _).trans_lt rl)
  refine ⟨r,s,by linarith,by exact_mod_cast lt,rh,by linarith,?_⟩
  apply ball
  change dist ((r:ℝ),(s:ℝ)) (1,1-t) < ε
  rw [Prod.dist_eq,max_lt_iff,Real.dist_eq,Real.dist_eq,abs_lt,abs_lt]
  constructor <;> constructor <;> linarith [le_max_left (1-ε) (1-t/2),min_le_left (1-t+ε) (1-t/2)]

/-- The supremum already holds at the public base driver on the actual
generated plane. The upper estimate above works at every driver. -/
theorem generated_anchor_error (setup : Set (Pair ℝ)) (c : Circle (generated (Frame.seed.domain ∪ setup)))
    {h : ℝ} (nonneg : 0 ≤ h) :
    IsLUB {e : ℝ | ∃ k l : DiskAnchor,
      0 < k.radius ∧ 0 < l.radius ∧ position c k.point ∈ generated (Frame.seed.domain ∪ setup) ∧
      position c l.point ∈ generated (Frame.seed.domain ∪ setup) ∧ dist k.point l.point ≤ h ∧
      e = dist (k.angle 0 : Angle) (l.angle 0 : Angle)} (min π (modulus h)) := by
  obtain ⟨K,roots,domain,_⟩ := generated_coordinate_field setup
  have mem (q : ℚ) (lo hi) : position c (anchor q lo hi).point ∈ generated (Frame.seed.domain ∪ setup) := by
    rw [anchor_point]; apply position_mem roots domain <;> simp
  constructor
  · rintro _ ⟨k,l,_,_,_,_,near,rfl⟩
    exact one_round_error_le near _
  · intro b upper
    by_contra! below
    rcases eq_or_lt_of_le nonneg with zero|pos
    · subst h
      let k := anchor (1/2) (by norm_num) (by norm_num)
      have inside := mem (1/2) (by norm_num) (by norm_num)
      have off : 0 < k.radius := by norm_num [k,anchor]
      have hb := upper (show 0 ∈ _ from ⟨k,k,off,off,inside,inside,
        (dist_self _).le,(dist_self _).symm⟩)
      simp [modulus,pi_pos.le] at below
      exact below.not_ge hb
    · obtain ⟨r,s,sl,lt,rh,near,large⟩ := rational_witness pos below
      have lt' : (s:ℝ) < r := by exact_mod_cast lt
      let k := anchor r (sl.trans lt') rh
      let l := anchor s sl (lt'.trans rh)
      have adjacent : dist k.point l.point ≤ h := by
        rw [anchor_point,anchor_point,dist_neg_neg,dist_eq_norm,← Complex.ofReal_sub,
          Complex.norm_real,Real.norm_eq_abs,abs_of_pos (sub_pos.mpr lt')]
        exact near
      have hb := upper (show angleGap (r,s) ∈ _ from
        ⟨k,l,sl.trans lt',sl,mem r (sl.trans lt') rh,mem s sl (lt'.trans rh),adjacent,
          by rw [anchor_phase,anchor_phase]; rfl⟩)
      exact large.not_ge hb

end
end RelationalCrypto.AngularSwing
