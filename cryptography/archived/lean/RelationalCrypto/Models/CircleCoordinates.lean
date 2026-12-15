import RelationalCrypto.Models.Sharpness
import RelationalSpace.Constructible.CoordinateField

/-! Transfer normalized parameters to the generated plane, including the
constructible sharpness witnesses of Proposition 3. -/
open RelationalSpace

namespace RelationalCrypto.AngularSwing
open Real Intersections CircleCipher ChordSwing
noncomputable section
variable {S : Set (Pair ℝ)}

def position (c : Circle S) (z : ℂ) :=
  applyTurn c.center c.base z.re (handed c.left*z.im)

theorem position_polar (c : Circle S) (r t : ℝ) :
    position c (complexPolar r t) = polar c.center c.base (handed c.left) r t := by
  simp [position,complexPolar,polar,mul_assoc]

theorem position_injective (c : Circle S) : Function.Injective (position c) := by
  have pos := dir_pos (Subtype.val_injective.ne c.distinct)
  let frame := radiusBasis c.center.val c.base.val pos
  intro z w eq
  have hit : frame.place (z.re,handed c.left*z.im) = frame.place (w.re,handed c.left*w.im) := by
    exact (radiusBasis_place pos (z.re, handed c.left*z.im)).trans
      (eq.trans (radiusBasis_place pos (w.re, handed c.left*w.im)).symm)
  have equal := congrArg frame.read hit
  simp only [frame.read_place] at equal
  have nz : handed c.left ≠ 0 := by intro h; simpa [h] using handed_unit c.left
  exact Complex.ext (congrArg Prod.fst equal) (mul_left_cancel₀ nz (congrArg Prod.snd equal))

theorem position_mem {K : Subfield ℝ} (roots : SqrtClosed K) (domain : S = Set.prod (K : Set ℝ) K)
    (c : Circle S) {z : ℂ} (re : z.re ∈ K) (im : z.im ∈ K) : position c z ∈ S := by
  obtain ⟨ox,oy⟩ := (show c.center.val ∈ Set.prod (K : Set ℝ) K from domain ▸ c.center.property)
  obtain ⟨bx,by'⟩ := (show c.base.val ∈ Set.prod (K : Set ℝ) K from domain ▸ c.base.property)
  have handedMem : handed c.left ∈ K := by
    have root := roots (1/3) (K.div_mem K.one_mem (natCast_mem K 3)) (by norm_num)
    unfold handed; split <;> first | exact root | exact K.neg_mem root
  have hx := K.sub_mem bx ox
  have hy := K.sub_mem by' oy
  apply (congrArg (fun T => position c z ∈ T) domain).mpr
  constructor
  · exact K.sub_mem (K.add_mem ox (K.mul_mem re hx))
      (K.mul_mem (K.mul_mem handedMem im) (K.add_mem hx (K.mul_mem (natCast_mem K 2) hy)))
  · exact K.add_mem (K.add_mem oy (K.mul_mem re hy))
      (K.mul_mem (K.mul_mem handedMem im) (K.add_mem (K.mul_mem (natCast_mem K 2) hx) hy))

theorem circle_radius (c : Circle S) : distanceSq c.base c.center = c.radiusSq := by
  dsimp [Circle.radiusSq,distanceSq,form,diff]; ring

theorem ray_position (c : Circle S) (r : ℝ) :
    distanceSq (position c (r : ℂ)) c.center = c.radiusSq*r^2 := by
  have p : complexPolar r 0 = r := by apply Complex.ext <;> simp [complexPolar]
  rw [← p,position_polar,polar_radius _ _ (handed_unit _),circle_radius]

theorem physical_sharpness (setup : Set (Pair ℝ)) (c d : Circle (generated (Frame.seed.domain ∪ setup)))
    (n : ℕ) {δ : ℝ} (pos : 0 < δ) :
    let atRound (j : ℕ) := if j%2=0 then c else d
    ∃ (r : ℕ → ℚ) (u : ℝ), (∀ j, 0 < (r j : ℝ) ∧ (r j : ℝ) < 1) ∧
      ((List.range n).map (fun j => position (atRound j) (r j))).Nodup ∧
      (∀ j, position (atRound j) (r j) ∈ generated (Frame.seed.domain ∪ setup) ∧
        0 < distanceSq (position (atRound j) (r j)) (atRound j).center ∧
        distanceSq (position (atRound j) (r j)) (atRound j).center < (atRound j).radiusSq) ∧
      0 < u ∧ u < π/2 ∧
      (∀ e ∈ [c,d], ∀ t ∈ [0,u,-u], position e (complexPolar 1 t) ∈ generated (Frame.seed.domain ∪ setup)) ∧
      let gap := dist (angles (raySteps (fun j => r j) (u,u) n)) (angles (raySteps (fun j => r j) (0,0) n))
      ((factors n).1-δ : ℝ)*u < gap ∧ ((factors n).1-δ : ℝ)*sin (u/2) < sin (gap/2) := by
  intro atRound
  obtain ⟨K,roots,domain,_⟩ := generated_coordinate_field setup
  let place (j : ℕ) (t : ℝ) := position (atRound j) (t : ℂ)
  obtain ⟨r,u,bounds,distinct,hu,hpi,⟨q,cu⟩,metrics⟩ := sharp_rays place
    (fun j => (position_injective (atRound j)).comp Complex.ofReal_injective) n pos
  have cosMem : cos u ∈ K := cu ▸ SubfieldClass.ratCast_mem K q
  have ns := sin_nonneg_of_nonneg_of_le_pi hu.le (by linarith [pi_pos])
  have sinMem : sin u ∈ K := by
    have h : 1-cos u^2 = sin u^2 := by linarith [sin_sq_add_cos_sq u]
    have root := roots _ (K.sub_mem K.one_mem (K.pow_mem cosMem 2)) (h ▸ sq_nonneg _)
    rwa [h,sqrt_sq ns] at root
  refine ⟨r,u,bounds,?_,fun j => ?_,hu,hpi,?_,metrics⟩
  · simpa [place] using distinct
  · have rad : 0 < (atRound j).radiusSq := circle_radius _ ▸ dir_pos (Subtype.val_injective.ne (atRound j).distinct)
    have member := position_mem roots domain (atRound j) (z := ((r j : ℝ) : ℂ)) (SubfieldClass.ratCast_mem K _) K.zero_mem
    rw [← Complex.ofReal_ratCast,ray_position]
    refine ⟨member,mul_pos rad (sq_pos_of_pos (bounds j).1),?_⟩
    nlinarith only [mul_pos rad (mul_pos (sub_pos.mpr (bounds j).2) (show 0 < 1+(r j : ℝ) by linarith [(bounds j).1]))]
  · intro e _ t ht
    simp only [List.mem_cons,List.not_mem_nil,or_false] at ht
    rcases ht with rfl|rfl|rfl
    · apply position_mem roots domain <;> simp [complexPolar]
    · apply position_mem roots domain <;> simpa [complexPolar] using (by assumption : _ ∈ K)
    · apply position_mem roots domain
      · simpa [complexPolar] using cosMem
      · simpa [complexPolar] using K.neg_mem sinMem

/-- One pair witnesses both metrics. Reversing the physical anchors and the
roles of the two inputs gives the inverse witnesses with the same gaps. -/
theorem sharp_both_metrics (r : ℕ → ℚ) (valid : ∀ j, 0 < (r j : ℝ) ∧ (r j : ℝ) < 1)
    (n : ℕ) {u R c : ℝ} (hu : 0 < u) (hπ : u < π/2) (radius : 0 < R)
    (large : let d := dist (angles (raySteps (fun j => r j) (u,u) n)) (angles (raySteps (fun j => r j) (0,0) n))
             c*u < d ∧ c*sin (u/2) < sin (d/2)) :
    let ks := rayKeys r valid n
    let p := angles (u,u)
    let q := angles (0,0)
    let exceeds := fun (p q a b : Torus) => c*dist p q < dist a b ∧ c*chord R p q < chord R a b
    exceeds p q (forward ks p) (forward ks q) ∧
    exceeds (-p.swap) (-q.swap) (backward ks.reverse (-p.swap)) (backward ks.reverse (-q.swap)) := by
  dsimp only
  rw [raySteps_forward,raySteps_forward,raySteps_backward,raySteps_backward]
  have eq : dist (angles (u,u)) (angles (0,0)) = u := by
    simp [angles,Prod.dist_eq,angle_norm,Angle.abs_toReal_coe_eq_self_iff.mpr ⟨hu.le,by linarith [pi_pos]⟩]
  have iso (a b : Torus) : dist (-a.swap) (-b.swap) = dist a b := by simp [Prod.dist_eq,max_comm]
  simp only [chord,iso,eq]
  have ch := mul_lt_mul_of_pos_left large.2 (show 0 < 2*R by positivity)
  constructor <;> exact ⟨large.1,by linarith only [ch]⟩

end
end RelationalCrypto.AngularSwing
