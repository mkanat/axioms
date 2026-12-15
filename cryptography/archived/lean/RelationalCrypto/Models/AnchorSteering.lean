import RelationalCrypto.Models.CircleCoordinates

/-! A finite step of Theorem 6. A rational grid point can steer the oriented
target gap throughout an open interval and avoid all earlier physical anchors. -/
namespace RelationalCrypto.AngularSwing
open Real Filter Set
open scoped Topology
noncomputable section

def shiftAt (z : ℂ) (x : ℝ) :=
  2*arccos ((1-‖z‖^2)/2+z.re*cos x+z.im*sin x)

theorem complexPolar_norm {r : ℝ} (hr : 0 ≤ r) (t : ℝ) : ‖complexPolar r t‖ = r := by
  apply (sq_eq_sq₀ (norm_nonneg _) hr).mp
  rw [← Complex.normSq_eq_norm_sq,Complex.normSq_apply]
  dsimp [complexPolar]
  linear_combination r^2*sin_sq_add_cos_sq t

theorem shiftAt_polar {r : ℝ} (hr : 0 ≤ r) (a x : ℝ) :
    shiftAt (complexPolar r a) x = shift r a x := by
  rw [shiftAt,complexPolar_norm hr,shift,openingCos,cos_sub]
  simp only [complexPolar]
  congr 2; ring

theorem shiftAt_continuous (x : ℝ) : Continuous (fun z => shiftAt z x) := by dsimp [shiftAt]; fun_prop

theorem gap_reduction {r : ℝ} (hr : 0 < r) (inside : r < 1) (x y : ℝ)
    (order : x ≤ y) (small : y-x ≤ π) :
    let a := (x+y)/2+π/2
    4*r/π*(y-x) ≤ shift r a x - shift r a y := by
  intro a
  have cx : cos (x-a) = -sin ((y-x)/2) := by
    rw [show x-a = -((y-x)/2)-π/2 by dsimp [a]; ring,cos_sub_pi_div_two,sin_neg]
  have cy : cos (y-a) = sin ((y-x)/2) := by
    rw [show y-a=(y-x)/2-π/2 by dsimp [a]; ring,cos_sub_pi_div_two]
  let A := openingCos r a x
  let B := openingCos r a y
  have dx := openingCos_bounds hr.le inside a x
  have dy := openingCos_bounds hr.le inside a y
  have low := mul_le_sin (by linarith : 0 ≤ (y-x)/2) (by linarith : (y-x)/2 ≤ π/2)
  have diff : B-A = 2*r*sin ((y-x)/2) := by dsimp [A,B,openingCos]; rw [cx,cy]; ring
  have sign : A ≤ B := by
    have s := sin_nonneg_of_nonneg_of_le_pi (by linarith : 0 ≤ (y-x)/2) (by linarith [pi_pos] : (y-x)/2 ≤ π)
    nlinarith only [diff,mul_nonneg hr.le s]
  have dist := abs_cos_sub_cos_le (arccos B) (arccos A)
  rw [cos_arccos dy.1.le dy.2.le,cos_arccos dx.1.le dx.2.le,abs_of_nonneg (sub_nonneg.mpr sign),
    abs_of_nonpos (sub_nonpos.mpr (arccos_le_arccos sign))] at dist
  change _ ≤ 2*arccos A-2*arccos B
  rw [show 4*r/π*(y-x) = 4*r*((2/π)*((y-x)/2)) by ring]
  linarith only [dist,diff,mul_le_mul_of_nonneg_left low hr.le]

theorem rational_in_open {X : Type*} (place : ℂ → X) (inj : Function.Injective place)
    (bad : List X) {U : Set ℂ} (openU : IsOpen U) (has : U.Nonempty) :
    ∃ z ∈ U, (∃ a b : ℚ, z = ⟨a,b⟩) ∧ place z ∉ bad := by
  obtain ⟨z,hz⟩ := has
  let mk : ℝ × ℝ → ℂ := fun p => ⟨p.1,p.2⟩
  have cont : Continuous mk := Complex.equivRealProdCLM.symm.continuous
  obtain ⟨ε,ep,ball⟩ := Metric.isOpen_iff.mp (openU.preimage cont) (z.re,z.im) (by simpa [mk] using hz)
  obtain ⟨b,lo,hi⟩ := exists_rat_btwn (show z.im < z.im+ε by linarith)
  obtain ⟨a,lo',hi',fresh⟩ := fresh_rational (fun x => place ⟨x,b⟩)
    (fun x y e => congrArg Complex.re (inj e)) bad (show z.re < z.re+ε by linarith)
  refine ⟨⟨a,b⟩,@ball ((a:ℝ),(b:ℝ)) ?_,⟨a,b,rfl⟩,fresh⟩
  change dist ((a:ℝ),(b:ℝ)) (z.re,z.im) < ε
  rw [Prod.dist_eq,max_lt_iff,Real.dist_eq,Real.dist_eq,abs_of_pos (sub_pos.mpr lo'),abs_of_pos (sub_pos.mpr lo)]
  constructor <;> linarith

theorem steer {X : Type*} (place : ℂ → X) (inj : Function.Injective place) (used : List X)
    {r M x y lo hi : ℝ} (hr : 0 < r) (margin : r < M) (unit : M < 1)
    (order : x ≤ y) (small : y-x ≤ π) (positive : 0 ≤ lo) (interval : lo < hi)
    (available : hi ≤ 4*r/π*(y-x)) :
    ∃ k : DiskAnchor, 0 < k.radius ∧ k.radius < M ∧ (∃ a b : ℚ, k.point = ⟨a,b⟩) ∧
      place k.point ∉ used ∧ lo < shift k.radius k.phase x-shift k.radius k.phase y ∧
      shift k.radius k.phase x-shift k.radius k.phase y < hi := by
  let a := (x+y)/2+π/2
  let drop := fun z : ℂ => shiftAt z x-shiftAt z y
  have cont : Continuous drop := (shiftAt_continuous x).sub (shiftAt_continuous y)
  let path := fun t : ℝ => drop (complexPolar t a)
  have cp : Continuous path := cont.comp (Complex.equivRealProdCLM.symm.continuous.comp ((continuous_id.mul continuous_const).prodMk (continuous_id.mul continuous_const)))
  have zero : path 0 = 0 := by simp [path,drop,shiftAt_polar le_rfl,shift,openingCos]
  have endpt : hi ≤ path r := by
    simpa [path,drop,shiftAt_polar hr.le,a] using available.trans (gap_reduction hr (margin.trans unit) x y order small)
  obtain ⟨t,ht,eq⟩ := intermediate_value_Icc hr.le cp.continuousOn
    (show (lo+hi)/2 ∈ Icc (path 0) (path r) by rw [zero]; constructor <;> linarith)
  let U := {z : ℂ | ‖z‖ < M ∧ lo < drop z ∧ drop z < hi}
  have op : IsOpen U := (isOpen_lt continuous_norm continuous_const).inter
    ((isOpen_lt continuous_const cont).inter (isOpen_lt cont continuous_const))
  obtain ⟨z,good,grid,fresh⟩ := rational_in_open place inj used op
    ⟨complexPolar t a,by
      change ‖complexPolar t a‖ < M ∧ lo < path t ∧ path t < hi
      rw [complexPolar_norm ht.1,eq]; exact ⟨ht.2.trans_lt margin,by linarith,by linarith⟩⟩
  have nn : z ≠ 0 := by
    intro no; have h := good.2.1; simp [no,drop,shiftAt] at h; linarith
  let k : DiskAnchor := ⟨‖z‖,z.arg,norm_nonneg _,good.1.trans unit⟩
  have represents : k.point = z := Complex.ext (Complex.norm_mul_cos_arg z) (Complex.norm_mul_sin_arg z)
  refine ⟨k,norm_pos_iff.mpr nn,good.1,represents ▸ grid,represents ▸ fresh,?_⟩
  rw [← shiftAt_polar k.nonneg,← shiftAt_polar k.nonneg]
  change lo < drop k.point ∧ drop k.point < hi
  rw [represents]; exact good.2

end
end RelationalCrypto.AngularSwing
