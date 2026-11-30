import RelationalCrypto.Models.AnchorSensitivity
import Mathlib.Analysis.SpecialFunctions.Trigonometric.Sinc

/-! Sharpness in §6.1. Only the limiting calculation puts anchors on a boundary.
The witnesses use rational radii and a constructible input direction. -/
namespace RelationalCrypto.AngularSwing
open Real Filter Set
open scoped Topology
noncomputable section

def raySteps (r : ℕ → ℝ) (p : ℝ × ℝ) : ℕ → ℝ × ℝ
  | 0 => p
  | n+1 => let q := raySteps r p n; (q.2+shift (r n) 0 q.1,q.1)

def angles (p : ℝ × ℝ) : Torus := (p.1,p.2)

theorem raySteps_continuous (p : ℝ × ℝ) (n : ℕ) : Continuous (fun r => raySteps r p n) := by
  induction n with
  | zero => exact continuous_const
  | succ n ih =>
    simp only [raySteps,shift,openingCos]
    fun_prop

theorem factors_mono : Monotone (fun n => (factors n).1) := by
  apply monotone_nat_of_le_succ
  intro n
  change (factors n).1 ≤ 2*(factors n).1+(factors n).2
  omega

theorem boundary_steps (n : ℕ) {u : ℝ} (hu : 0 ≤ u) (small : (factors n).1*u ≤ π) :
    raySteps (fun _ => 1) (u,u) n = ((factors n).1*u,(factors n).2*u) := by
  induction n with
  | zero => simp [raySteps,factors]
  | succ n ih =>
    have order : ((factors n).1 : ℝ) ≤ (factors (n+1)).1 := by exact_mod_cast factors_mono n.le_succ
    have h := (mul_le_mul_of_nonneg_right order hu).trans small
    rw [raySteps,ih h]
    simp only [shift,openingCos,one_pow,sub_self,zero_div,zero_add,one_mul,sub_zero,
      arccos_cos (mul_nonneg (Nat.cast_nonneg _) hu) h,factors,Nat.cast_mul,Nat.cast_add,Nat.cast_ofNat]
    congr 1; ring

theorem boundary_separation (n : ℕ) {u : ℝ} (hu : 0 ≤ u) (small : (factors n).1*u ≤ π) :
    dist (angles (raySteps (fun _ => 1) (u,u) n)) (angles (raySteps (fun _ => 1) (0,0) n)) =
      (factors n).1*u := by
  have lower : ((factors n).2 : ℝ)*u ≤ (factors n).1*u := by
    apply mul_le_mul_of_nonneg_right _ hu; exact_mod_cast (factors_pos n).2
  have norm' {t : ℝ} (ht : 0 ≤ t) (hle : t ≤ π) : ‖(t : Angle)‖ = t := by
    rw [angle_norm,Angle.abs_toReal_coe_eq_self_iff.mpr ⟨ht,hle⟩]
  rw [boundary_steps n hu small,boundary_steps n le_rfl (by simpa using pi_pos.le)]
  simp only [angles,Prod.dist_eq,mul_zero,Angle.coe_zero,dist_zero_right]
  rw [norm' (mul_nonneg (Nat.cast_nonneg _) hu) small,
    norm' (mul_nonneg (Nat.cast_nonneg _) hu) (lower.trans small),max_eq_left lower]

/-- Choose a rational cosine, so both components of the starting direction
belong to every square-root-closed coordinate field of space §4.2. -/
theorem sharp_input {L δ : ℝ} (hL : 0 < L) (hδ : 0 < δ) :
    ∃ u : ℝ, 0 < u ∧ u < π/2 ∧ L*u < π ∧ (∃ t : ℚ, cos u = t) ∧
      (L-δ)*sin (u/2) < sin (L*u/2) := by
  let F := fun u : ℝ => L*sinc (L*u/2)-(L-δ)*sinc (u/2)
  have cont : Continuous F := by dsimp [F]; fun_prop
  have nh : ∀ᶠ u in 𝓝 (0:ℝ), 0 < F u ∧ u < π/2 ∧ L*u < π := by
    filter_upwards [cont.continuousAt.tendsto.eventually_const_lt (by simpa [F] using hδ : 0 < F 0),
      (gt_mem_nhds (by linarith [pi_pos] : (0:ℝ)<π/2)),
      (continuous_const.mul continuous_id : Continuous (fun x : ℝ => L*x)).continuousAt.tendsto.eventually_lt_const
        (by simpa using pi_pos : L*0 < π)] with x h j k using ⟨h,j,k⟩
  obtain ⟨ε,positive,within⟩ := Metric.mem_nhds_iff.mp nh
  let a := min (ε/2) (π/4)
  have ha : 0 < a := lt_min (by linarith) (by linarith [pi_pos])
  have api : a ≤ π := (min_le_right _ _).trans (by linarith [pi_pos])
  have low : cos a < 1 := by simpa using cos_lt_cos_of_nonneg_of_le_pi le_rfl api ha
  obtain ⟨t,below,above⟩ := exists_rat_btwn low
  let u := arccos (t:ℝ)
  have up : 0 < u := arccos_pos.mpr above
  have ut : u < a := by
    rw [← arccos_cos ha.le api]
    exact strictAntiOn_arccos ⟨(neg_one_le_cos a),cos_le_one _⟩ ⟨(neg_one_le_cos a).trans below.le,above.le⟩ below
  have atU := within (show u ∈ Metric.ball 0 ε by
    rw [Metric.mem_ball,Real.dist_eq,sub_zero,abs_of_pos up]; linarith [min_le_left (ε/2) (π/4)])
  refine ⟨u,up,atU.2.1,atU.2.2,⟨t,cos_arccos ((neg_one_le_cos a).trans below.le) above.le⟩,?_⟩
  have nz : L*u/2 ≠ 0 := ne_of_gt (by positivity)
  have h := atU.1
  simp only [F,sinc_of_ne_zero nz,sinc_of_ne_zero (show u/2 ≠ 0 by positivity)] at h
  field_simp [hL.ne',up.ne'] at h
  nlinarith only [h]

/-- Infinitely many rational parameters in any open interval remain available
after excluding finitely many physical positions on an injective ray. -/
theorem fresh_rational {X : Type*} (place : ℝ → X) (inj : Function.Injective place)
    (bad : List X) {a b : ℝ} (gap : a < b) :
    ∃ q : ℚ, a < q ∧ (q : ℝ) < b ∧ place q ∉ bad := by
  induction bad generalizing a b with
  | nil => obtain ⟨q,p,t⟩ := exists_rat_btwn gap; exact ⟨q,p,t,by simp⟩
  | cons x xs ih =>
    obtain ⟨q,p,t,fresh⟩ := ih gap
    by_cases hit : place q = x
    · obtain ⟨q',p',t',fresh'⟩ := ih t
      exact ⟨q',p.trans p',t',(by simp only [List.mem_cons,not_or]; exact
        ⟨fun h => (ne_of_gt p') (inj (h.trans hit.symm)),fresh'⟩)⟩
    · exact ⟨q,p,t,(by simp only [List.mem_cons,not_or]; exact ⟨hit,fresh⟩)⟩

/-- Choose every parameter close to the boundary and exclude earlier physical
positions, even when the two driving disks overlap. -/
theorem fresh_rays {X : Type*} (place : ℕ → ℝ → X) (inj : ∀ j, Function.Injective (place j))
    {a : ℝ} (gap : a < 1) (n : ℕ) :
    ∃ r : ℕ → ℚ, (∀ j, a < r j ∧ (r j : ℝ) < 1) ∧
      ((List.range n).map (fun j => place j (r j))).Nodup := by
  classical
  induction n with
  | zero => obtain ⟨q,p,t⟩ := exists_rat_btwn gap; exact ⟨fun _ => q,fun _ => ⟨p,t⟩,by simp⟩
  | succ n ih =>
    obtain ⟨r,bounds,distinct⟩ := ih
    obtain ⟨q,lo,hi,fresh⟩ := fresh_rational (place n) (inj n) ((List.range n).map (fun j => place j (r j))) gap
    let r' := Function.update r n q
    refine ⟨r',fun j => ?_,?_⟩
    · by_cases h : j=n
      · simp [r',h,lo,hi]
      · simpa [r',Function.update_of_ne h] using bounds j
    · have same : (List.range n).map (fun j => place j (r' j)) = (List.range n).map (fun j => place j (r j)) := by
        apply List.map_congr_left
        intro j hj
        simp [r',Function.update_of_ne (List.mem_range.mp hj).ne]
      rw [List.range_succ,List.map_append,same]
      simp [r',List.nodup_append,distinct]
      simpa using fresh

theorem sharp_rays {X : Type*} (place : ℕ → ℝ → X) (injective : ∀ j, Function.Injective (place j))
    (n : ℕ) {δ : ℝ} (positive : 0 < δ) :
    ∃ (r : ℕ → ℚ) (u : ℝ), (∀ j, 0 < (r j : ℝ) ∧ (r j : ℝ) < 1) ∧
      ((List.range n).map (fun j => place j (r j))).Nodup ∧
      0 < u ∧ u < π/2 ∧ (∃ q : ℚ, cos u = q) ∧
      let d := dist (angles (raySteps (fun j => r j) (u,u) n)) (angles (raySteps (fun j => r j) (0,0) n))
      ((factors n).1-δ : ℝ)*u < d ∧ ((factors n).1-δ : ℝ)*sin (u/2) < sin (d/2) := by
  let L : ℝ := (factors n).1
  have pos : 0 < L := by dsimp [L]; exact_mod_cast lt_of_lt_of_le (factors_pos n).1 (factors_pos n).2
  obtain ⟨u,hu,hpi,hLu,rat,limChord⟩ := sharp_input pos positive
  let bound (m : ℕ) : ℝ := 1-1/(m+1)
  have approx (m : ℕ) := fresh_rays place injective (a := bound m) (by dsimp [bound]; linarith [show (0:ℝ)<1/(m+1) by positivity]) n
  choose r hr hn using approx
  have tends : Tendsto (fun m j => (r m j : ℝ)) atTop (𝓝 (fun _ => (1:ℝ))) := by
    apply tendsto_pi_nhds.mpr
    intro j
    have hb : Tendsto bound atTop (𝓝 1) := by
      simpa [bound] using (tendsto_const_nhds (x := (1:ℝ))).sub (tendsto_one_div_add_atTop_nhds_zero_nat (𝕜 := ℝ))
    exact tendsto_of_tendsto_of_tendsto_of_le_of_le hb tendsto_const_nhds (fun m => (hr m j).1.le) (fun m => (hr m j).2.le)
  have conv (x : ℝ × ℝ) := (raySteps_continuous x n).continuousAt.tendsto.comp tends
  have ca : Continuous angles := (Angle.continuous_coe.comp continuous_fst).prodMk (Angle.continuous_coe.comp continuous_snd)
  have cd := (ca.continuousAt.tendsto.comp (conv (u,u))).dist (ca.continuousAt.tendsto.comp (conv (0,0)))
  rw [boundary_separation n hu.le hLu.le] at cd
  have first := cd.eventually_const_lt (show (L-δ)*u < (factors n).1*u by dsimp [L]; nlinarith [mul_pos positive hu])
  have second := (continuous_sin.continuousAt.tendsto.comp (cd.div_const 2)).eventually_const_lt limChord
  obtain ⟨m,dm,dc⟩ := (first.and second).exists
  refine ⟨r m,u,fun j => ⟨?_,(hr m j).2⟩,hn m,hu,hpi,rat,dm,dc⟩
  apply lt_of_le_of_lt _ (hr m j).1
  dsimp [bound]
  have den : (0:ℝ) < m+1 := by positivity
  have le : 1/(m+1:ℝ) ≤ 1 := (div_le_iff₀ den).mpr (by simp)
  linarith

def rayKeys (r : ℕ → ℚ) (valid : ∀ j, 0 < (r j : ℝ) ∧ (r j : ℝ) < 1) (n : ℕ) :=
  (List.range n).map fun j => (⟨r j,0,(valid j).1.le,(valid j).2⟩ : DiskAnchor)

theorem raySteps_forward (r : ℕ → ℚ) (valid : ∀ j, 0 < (r j : ℝ) ∧ (r j : ℝ) < 1)
    (p : ℝ × ℝ) (n : ℕ) :
    forward (rayKeys r valid n) (angles p) = angles (raySteps (fun j => r j) p n) := by
  induction n with
  | zero => rfl
  | succ n ih =>
    simp only [rayKeys,List.range_succ,List.map_append,List.map_cons,List.map_nil,
      forward,steps,List.foldl_append,List.foldl_cons,List.foldl_nil] at ih ⊢
    rw [ih]
    simp [displacement,angles,raySteps,DiskAnchor.angle,phaseShift_coe,Angle.coe_add]

theorem raySteps_backward (r : ℕ → ℚ) (valid : ∀ j, 0 < (r j : ℝ) ∧ (r j : ℝ) < 1)
    (p : ℝ × ℝ) (n : ℕ) :
    backward (rayKeys r valid n).reverse (-(angles p).swap) = -(angles (raySteps (fun j => r j) p n)).swap := by
  have go (m : ℕ) : steps ((rayKeys r valid m).map (fun k x => -k.angle x)) (-angles p) =
      -angles (raySteps (fun j => r j) p m) := by
    induction m with
    | zero => rfl
    | succ m ih =>
      simp only [rayKeys,List.range_succ,List.map_append,List.map_cons,List.map_nil,
        steps,List.foldl_append,List.foldl_cons,List.foldl_nil] at ih ⊢
      rw [ih]
      ext <;> simp [displacement,angles,raySteps,DiskAnchor.angle,← Angle.coe_neg,phaseShift_coe,
        shift,openingCos,Angle.coe_add,add_comm]
  simpa [backward,Prod.swap_neg] using congrArg Prod.swap (go n)

end
end RelationalCrypto.AngularSwing
