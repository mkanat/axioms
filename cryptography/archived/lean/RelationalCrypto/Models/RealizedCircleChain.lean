import RelationalCrypto.Models.AntipodalCollapse

/-! Identify complete finite angular chains with the compass permutations on the
generated circles. The component that moves becomes the driver of the next round. -/
open RelationalSpace

namespace RelationalCrypto.AngularSwing
open Real Intersections CircleCipher
noncomputable section
variable {S : Set (Pair ℝ)}

def boundaryPosition (c : Circle S) (t : Angle) := position c ⟨t.cos,t.sin⟩

theorem boundaryPosition_coe (c : Circle S) (t : ℝ) :
    boundaryPosition c t = polar c.center c.base (handed c.left) 1 t := by
  simpa [boundaryPosition,complexPolar] using position_polar c 1 t

theorem boundaryPosition_injective (c : Circle S) : Function.Injective (boundaryPosition c) := by
  intro t u eq
  have e := position_injective c eq
  have equal := Angle.cos_sin_inj (θ := t.toReal) (ψ := u.toReal)
    (by simpa [Angle.cos_toReal] using congrArg Complex.re e)
    (by simpa [Angle.sin_toReal] using congrArg Complex.im e)
  simpa using equal

def coordinate (c : Circle S) (p : c.Boundary) : Angle := (represent_boundary c p).choose

theorem coordinate_spec (c : Circle S) (p : c.Boundary) : boundaryPosition c (coordinate c p) = p.val.val :=
  (boundaryPosition_coe c _).trans (represent_boundary c p).choose_spec

theorem coordinate_driven (closed : Closed S) (a b : Circle S) (ab : a.radiusSq = b.radiusSq)
    (k : a.Interior) (param : DiskAnchor) (rep : position a param.point = k.val.val)
    (x : a.Boundary) (y : b.Boundary) :
    coordinate b (Circle.driven closed a b ab k x y) = coordinate b y + (param.angle (coordinate a x) : Angle) := by
  apply boundaryPosition_injective
  rw [coordinate_spec]
  let u := (coordinate a x).toReal
  let t := (coordinate b y).toReal
  have xs : polar a.center a.base (handed a.left) 1 u = x.val.val := by
    rw [← boundaryPosition_coe]; simpa [u] using coordinate_spec a x
  have ys : polar b.center b.base (handed b.left) 1 t = y.val.val := by
    rw [← boundaryPosition_coe]; simpa [t] using coordinate_spec b y
  have key := (position_polar a param.radius param.phase).symm.trans rep
  have hit := driven_angle closed a b ab k x y param.nonneg param.interior key xs ys
  rw [hit,← boundaryPosition_coe,Angle.coe_add]
  simp only [u,t,Angle.coe_toReal]
  rw [← phaseShift_coe,Angle.coe_toReal]; rfl

/-- Each constructor supplies the actual held anchor and an actual Form III
permutation. The final factors are swapped at odd depth. -/
inductive Realizes (closed : Closed S) : (a b c d : Circle S) → List DiskAnchor →
    ((a.Boundary × b.Boundary) ≃ (c.Boundary × d.Boundary)) → Prop where
  | done (a b) : Realizes closed a b a b [] (Equiv.refl _)
  | step {a b c d ks e} (ab : a.radiusSq = b.radiusSq) (k : a.Interior) (param : DiskAnchor)
      (rep : position a param.point = k.val.val) (tail : Realizes closed b a c d ks e) :
      Realizes closed a b c d (param :: ks) (((Circle.typeI closed a b ab k).trans (Equiv.prodComm _ _)).trans e)

def coordinates (a b : Circle S) (p : a.Boundary × b.Boundary) : Torus :=
  (coordinate a p.1,coordinate b p.2)

theorem Realizes.forward_spec {closed : Closed S} {a b c d ks e} (run : Realizes closed a b c d ks e) (p) :
    coordinates c d (e p) = forward ks (coordinates a b p) := by
  induction run with
  | done => rfl
  | @step a b c d ks e ab k param rep tail ih =>
    rw [Equiv.trans_apply,ih]
    change forward ks (coordinate b (Circle.driven closed a b ab k p.1 p.2),coordinate a p.1) =
      forward ks (displacement param.angle (coordinates a b p))
    rw [coordinate_driven closed a b ab k param rep]; rfl

theorem Realizes.backward_spec {closed : Closed S} {a b c d ks e} (run : Realizes closed a b c d ks e) (q) :
    coordinates a b (e.symm q) = backward ks (coordinates c d q) := by
  have eq := run.forward_spec (e.symm q)
  rw [Equiv.apply_symm_apply] at eq
  rw [eq,backward_forward]

theorem normalized_radius (c : Circle S) (k : DiskAnchor) :
    distanceSq (position c k.point) c.center = c.radiusSq*k.radius^2 := by
  rw [DiskAnchor.point,position_polar,polar_radius _ _ (handed_unit _),circle_radius]

/-- Rational normalized coordinates provide actual interior anchors on either
public circle. Any finite sequence of such anchors can be run. -/
theorem realized_of_mem (closed : Closed S) (a b : Circle S) (ab : a.radiusSq = b.radiusSq)
    (ks : List DiskAnchor) (held : ∀ k ∈ ks, ∀ c ∈ [a,b], position c k.point ∈ S) :
    ∃ c d e, Realizes closed a b c d ks e := by
  induction ks generalizing a b with
  | nil => exact ⟨_,_,_,.done a b⟩
  | cons k ks ih =>
    obtain ⟨c,d,e,tail⟩ := ih b a ab.symm fun l hl t ht =>
      held l (List.mem_cons_of_mem _ hl) t (by simpa [or_comm] using ht)
    have rad : 0 < a.radiusSq := circle_radius _ ▸ dir_pos (Subtype.val_injective.ne a.distinct)
    have interior : distanceSq (position a k.point) a.center < a.radiusSq := by
      rw [normalized_radius]
      nlinarith only [mul_pos rad (mul_pos (sub_pos.mpr k.interior) (show 0 < 1+k.radius by linarith [k.nonneg]))]
    let key : a.Interior := ⟨⟨_,held k (by simp) a (by simp)⟩,interior⟩
    exact ⟨c,d,_,.step ab key k rfl tail⟩

open Filter in
theorem generated_antipodal_collapse (setup : Set (Pair ℝ)) (a b : Circle (generated (Frame.seed.domain ∪ setup)))
    (ab : a.radiusSq = b.radiusSq) {R limit : ℝ} (radius : 0 < R) (scale : a.radiusSq=R^2)
    (positive : 0 < limit) (inside : limit < R) :
    let c (n : ℕ) := if n%2=0 then a else b
    ∃ k : ℕ → DiskAnchor,
      (∀ n, position (c n) (k n).point ∈ generated (Frame.seed.domain ∪ setup) ∧
        0 < distanceSq (position (c n) (k n).point) (c n).center ∧
        distanceSq (position (c n) (k n).point) (c n).center < limit^2) ∧
      Function.Injective (fun n => position (c n) (k n).point) ∧
      (∀ n, ∃ c d e, Realizes (generated_closed _) a b c d (anchorPrefix k n) e) ∧
      (∀ e ∈ [a,b], ∀ t ∈ [(0:ℝ),π], boundaryPosition e t ∈ generated (Frame.seed.domain ∪ setup)) ∧
      chord R (angles (0,0)) (angles (π,π)) = 2*R ∧
      Tendsto (fun n => chord R (forward (anchorPrefix k n) (angles (0,0))) (forward (anchorPrefix k n) (angles (π,π)))) atTop (nhds 0) := by
  intro c
  obtain ⟨K,roots,domain,_⟩ := generated_coordinate_field setup
  obtain ⟨k,keys,fresh,collapse⟩ := antipodal_sequence (fun n => position (c n)) (fun n => position_injective (c n))
    (div_pos positive radius) ((div_lt_one radius).mpr inside)
  have mem (n : ℕ) (e : Circle (generated (Frame.seed.domain ∪ setup))) : position e (k n).point ∈ generated (Frame.seed.domain ∪ setup) := by
    obtain ⟨x,y,grid⟩ := (keys n).2.2
    rw [grid]; exact position_mem roots domain e (SubfieldClass.ratCast_mem K x) (SubfieldClass.ratCast_mem K y)
  refine ⟨k,fun n => ⟨mem n _,?_⟩,fresh,fun n => realized_of_mem (generated_closed _) a b ab _ ?_,?_,collapse_chords collapse R⟩
  · have common : (c n).radiusSq=R^2 := by dsimp [c]; split <;> first | exact scale | exact ab.symm.trans scale
    have h := (lt_div_iff₀ radius).mp (keys n).2.1
    rw [normalized_radius,common,← mul_pow]
    constructor
    · exact sq_pos_of_pos (mul_pos radius (keys n).1)
    · exact (sq_lt_sq₀ (mul_pos radius (keys n).1).le positive.le).mpr (by linarith)
  · intro j hj e _
    obtain ⟨i,_,rfl⟩ := List.mem_map.mp hj
    exact mem i e
  · intro e _ t ht
    simp only [List.mem_cons,List.not_mem_nil,or_false] at ht
    rcases ht with rfl|rfl <;> apply position_mem roots domain <;> simp

end
end RelationalCrypto.AngularSwing
