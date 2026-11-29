import RelationalCrypto.Models.AnchorSteering

/-! A single sequence for Theorem 6. Each new round steers its target into
the next, slightly smaller interval. All choices occur in open sets. -/
namespace RelationalCrypto.AngularSwing
open Real Filter Set
open scoped Topology
noncomputable section

private structure History (X : Type*) where
  p : ℝ × ℝ
  q : ℝ × ℝ
  used : List X

private def realStep (k : DiskAnchor) (p : ℝ × ℝ) : ℝ × ℝ := (p.2+shift k.radius k.phase p.1,p.1)

private def History.next {X} (s : History X) (atKey : ℂ → X) (k : DiskAnchor) : History X :=
  ⟨realStep k s.p,realStep k s.q,atKey k.point :: s.used⟩

private structure Controlled {X} (ρ scale : ℝ) (s : History X) : Prop where
  driver_lo : ρ*scale ≤ s.q.1-s.p.1
  driver_hi : s.q.1-s.p.1 ≤ scale
  target_lo : ρ*scale ≤ s.q.2-s.p.2
  target_hi : s.q.2-s.p.2 ≤ scale/ρ

private theorem next_controlled {X : Type*} (place : ℂ → X) (inj : Function.Injective place)
    {ρ r M scale : ℝ} (rpos : 0 < r) (margin : r < M) (unit : M < 1)
    (lower : 1/2 ≤ ρ) (upper : ρ < 1) (rate : 4*(1-ρ) ≤ 4*r/π*ρ)
    (scalePos : 0 < scale) (scaleMax : scale ≤ π) (s : History X) (ok : Controlled ρ scale s) :
    ∃ k : DiskAnchor, 0 < k.radius ∧ k.radius < M ∧ (∃ a b : ℚ, k.point = ⟨a,b⟩) ∧
      place k.point ∉ s.used ∧ Controlled ρ (scale*ρ) (s.next place k) := by
  have pos : 0 < ρ := by linarith
  let lo := (s.q.2-s.p.2)-scale*ρ
  let hi := (s.q.2-s.p.2)-scale*ρ^2
  have lo0 : 0 ≤ lo := by dsimp [lo]; linarith [ok.target_lo]
  have lh : lo < hi := by dsimp [lo,hi]; nlinarith only [mul_pos scalePos (mul_pos pos (sub_pos.mpr upper))]
  have recip : 1/ρ ≤ 1+2*(1-ρ) := (div_le_iff₀ pos).mpr (by nlinarith only [mul_nonneg (sub_nonneg.mpr lower) (sub_nonneg.mpr upper.le)])
  have coef : 1/ρ-ρ^2 ≤ 4*r/π*ρ := by nlinarith only [recip,sq_nonneg (ρ-1),rate]
  have available : hi ≤ 4*r/π*(s.q.1-s.p.1) := by
    have h := mul_le_mul_of_nonneg_right coef scalePos.le
    have d := mul_le_mul_of_nonneg_left ok.driver_lo (show 0 ≤ 4*r/π by positivity)
    have t := ok.target_hi
    dsimp [hi]; simp only [div_eq_mul_inv] at h d t ⊢
    linarith only [h,d,t]
  obtain ⟨k,kp,km,grid,fresh,gap₁,gap₂⟩ := steer place inj s.used rpos margin unit
    (by linarith [ok.driver_lo,mul_pos pos scalePos]) (ok.driver_hi.trans scaleMax) lo0 lh available
  refine ⟨k,kp,km,grid,fresh,?_⟩
  dsimp [lo,hi] at gap₁ gap₂
  constructor
  · dsimp [History.next,realStep]; linarith only [gap₂]
  · dsimp [History.next,realStep]; linarith only [gap₁]
  · change _ ≤ s.q.1-s.p.1
    nlinarith only [ok.driver_lo,mul_pos scalePos (mul_pos pos (sub_pos.mpr upper))]
  · change s.q.1-s.p.1 ≤ scale*ρ/ρ
    simpa only [mul_div_cancel_right₀ _ pos.ne'] using ok.driver_hi

private theorem step_angles (k : DiskAnchor) (p : ℝ × ℝ) :
    displacement k.angle (angles p) = angles (realStep k p) := by
  simp [displacement,DiskAnchor.angle,angles,realStep,phaseShift_coe,Angle.coe_add]

def anchorPrefix (k : ℕ → DiskAnchor) (n : ℕ) := (List.range n).map k

/-- The locations may be actual positions in overlapping public disks.
The returned sequence avoids all prior positions in their common plane. -/
theorem antipodal_sequence {X : Type*} (place : ℕ → ℂ → X) (injective : ∀ n, Function.Injective (place n))
    {M : ℝ} (mpos : 0 < M) (unit : M < 1) :
    ∃ k : ℕ → DiskAnchor, (∀ n, 0 < (k n).radius ∧ (k n).radius < M ∧ ∃ a b : ℚ, (k n).point = ⟨a,b⟩) ∧
      Function.Injective (fun n => place n (k n).point) ∧
      Tendsto (fun n => dist (forward (anchorPrefix k n) (angles (0,0))) (forward (anchorPrefix k n) (angles (π,π)))) atTop (𝓝 0) := by
  let r := M/2
  have rp : 0 < r := by dsimp [r]; linarith
  have rm : r < M := by dsimp [r]; linarith
  let c := 4*r/π
  have cp : 0 < c := by dsimp [c]; positivity
  let shrink := min (1/8) (c/16)
  let ρ := 1-shrink
  have lp : 0 < shrink := lt_min (by norm_num) (by positivity)
  have l₁ : shrink ≤ 1/8 := min_le_left _ _
  have l₂ : shrink ≤ c/16 := min_le_right _ _
  have lower : 1/2 ≤ ρ := by dsimp [ρ]; linarith
  have upper : ρ < 1 := by dsimp [ρ]; linarith
  have pos : 0 < ρ := by linarith
  have rate : 4*(1-ρ) ≤ c*ρ := by dsimp [ρ]; nlinarith only [l₂,mul_le_mul_of_nonneg_left lower cp.le,show ρ=1-shrink by rfl]
  let scale (n : ℕ) := π*ρ^n
  have sp (n : ℕ) : 0 < scale n := by dsimp [scale]; positivity
  have sm (n : ℕ) : scale n ≤ π := by
    dsimp [scale]; exact (mul_le_of_le_one_right pi_pos.le (pow_le_one₀ pos.le upper.le))
  let State (n : ℕ) := {s : History X // Controlled ρ (scale n) s}
  have existsNext (n : ℕ) (s : State n) := next_controlled (place n) (injective n) rp rm unit lower upper rate (sp n) (sm n) s.val s.property
  let key (n : ℕ) (s : State n) := (existsNext n s).choose
  let move (n : ℕ) (s : State n) : State (n+1) :=
    ⟨s.val.next (place n) (key n s),by simpa [scale,pow_succ,mul_assoc,key] using (existsNext n s).choose_spec.2.2.2.2⟩
  let start : State 0 := ⟨⟨(0,0),(π,π),[]⟩,by
    constructor <;> simp only [scale,pow_zero,mul_one,sub_zero]
    · nlinarith only [mul_nonneg pi_pos.le (sub_nonneg.mpr upper.le)]
    · rfl
    · nlinarith only [mul_nonneg pi_pos.le (sub_nonneg.mpr upper.le)]
    · apply (le_div_iff₀ pos).mpr; nlinarith only [mul_nonneg pi_pos.le (sub_nonneg.mpr upper.le)]⟩
  let run (n : ℕ) : State n := Nat.rec start move n
  let k (n : ℕ) := key n (run n)
  have next (n : ℕ) : (run (n+1)).val = (run n).val.next (place n) (k n) := rfl
  have property (n : ℕ) := (existsNext n (run n)).choose_spec
  have held {i n : ℕ} (earlier : i < n) : place i (k i).point ∈ (run n).val.used := by
    induction n with
    | zero => omega
    | succ n ih =>
      rw [next]
      obtain h|rfl := lt_or_eq_of_le (Nat.le_of_lt_succ earlier)
      · exact List.mem_cons_of_mem _ (ih h)
      · exact List.mem_cons_self
  have different {i j : ℕ} (lt : i < j) : place i (k i).point ≠ place j (k j).point := by
    intro same; exact (property j).2.2.2.1 (same ▸ held lt)
  refine ⟨k,fun n => ⟨(property n).1,(property n).2.1,(property n).2.2.1⟩,
    fun i j eq => by rcases lt_trichotomy i j with lt|same|gt; exacts [(different lt eq).elim,same,(different gt eq.symm).elim],?_⟩
  have realizes (n : ℕ) :
      forward (anchorPrefix k n) (angles (0,0)) = angles (run n).val.p ∧
      forward (anchorPrefix k n) (angles (π,π)) = angles (run n).val.q := by
    induction n with
    | zero => exact ⟨rfl,rfl⟩
    | succ n ih =>
      simp only [anchorPrefix,List.range_succ,List.map_append,List.map_cons,List.map_nil,forward,steps,
        List.foldl_append,List.foldl_cons,List.foldl_nil] at ih ⊢
      rw [ih.1,ih.2,next,step_angles,step_angles]
      exact ⟨rfl,rfl⟩
  have le (n : ℕ) : dist (forward (anchorPrefix k n) (angles (0,0))) (forward (anchorPrefix k n) (angles (π,π))) ≤ scale n/ρ := by
    rw [(realizes n).1,(realizes n).2,Prod.dist_eq,max_le_iff]
    have ok := (run n).property
    have nonneg := mul_nonneg pos.le (sp n).le
    have bound : scale n ≤ scale n/ρ := (le_div_iff₀ pos).mpr (mul_le_of_le_one_right (sp n).le upper.le)
    constructor
    · exact (coe_dist_le _ _).trans (by rw [abs_of_nonpos (by linarith only [ok.driver_lo,nonneg])]; linarith [ok.driver_hi])
    · exact (coe_dist_le _ _).trans (by rw [abs_of_nonpos (by linarith only [ok.target_lo,nonneg])]; linarith [ok.target_hi])
  apply squeeze_zero (fun _ => dist_nonneg) le
  simpa [scale] using ((tendsto_pow_atTop_nhds_zero_of_lt_one pos.le upper).const_mul π).div_const ρ

/-- Initial diameter separation and convergence in physical chord units. -/
theorem collapse_chords {k : ℕ → DiskAnchor}
    (collapse : Tendsto (fun n => dist (forward (anchorPrefix k n) (angles (0,0))) (forward (anchorPrefix k n) (angles (π,π)))) atTop (𝓝 0))
    (R : ℝ) :
    chord R (angles (0,0)) (angles (π,π)) = 2*R ∧
    Tendsto (fun n => chord R (forward (anchorPrefix k n) (angles (0,0))) (forward (anchorPrefix k n) (angles (π,π)))) atTop (𝓝 0) := by
  constructor
  · simp [chord,angles,Prod.dist_eq,angle_norm,Angle.toReal_pi,abs_of_pos pi_pos]
  · simpa [chord] using ((continuous_sin.continuousAt.tendsto.comp (collapse.div_const 2)).const_mul (2*R))

end
end RelationalCrypto.AngularSwing
