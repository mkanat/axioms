import RelationalCrypto.Models.AngularSwing
import Mathlib.Topology.Covering.AddCircle

/-! Non-affinity of the first four alternating lifts in §5.3. -/
namespace RelationalCrypto.AngularSwing
open Real Set Filter
open scoped Topology
noncomputable section

structure Anchor where
  r : ℝ
  phase : ℝ
  positive : 0 < r
  interior : r < 1

def Anchor.f (k : Anchor) := shift k.r k.phase

theorem Anchor.varies (k : Anchor) {a b t : ℝ} (ab : a < b) :
    ¬ ∀ u ∈ Ioo a b, k.f u = t := by
  intro flat
  have cosFlat (x : ℝ) (hx : x ∈ Ioo a b) :
      cos (x-k.phase) = (cos (t/2)-(1-k.r^2)/2)/k.r := by
    have value := flat x hx
    change 2*arccos _ = t at value
    have eq : t/2 = arccos (openingCos k.r k.phase x) := by linarith
    have range := openingCos_bounds k.positive.le k.interior k.phase x
    rw [eq,cos_arccos range.1.le range.2.le,eq_div_iff k.positive.ne']
    dsimp [openingCos]; ring
  have sinFlat (x : ℝ) (hx : x ∈ Ioo a b) : sin (x-k.phase) = 0 := by
    have h := ((hasDerivAt_cos (x-k.phase)).comp x ((hasDerivAt_id x).sub_const k.phase))
    have near : (fun y => cos (y-k.phase)) =ᶠ[𝓝 x] (fun _ => (cos (t/2)-(1-k.r^2)/2)/k.r) :=
      Filter.mem_of_superset (isOpen_Ioo.mem_nhds hx) (fun y hy => cosFlat y hy)
    have zero := (hasDerivAt_const x ((cos (t/2)-(1-k.r^2)/2)/k.r)).congr_of_eventuallyEq near
    simpa using h.unique zero
  obtain ⟨x,xa,xb⟩ := exists_between ab
  have mem : x ∈ Ioo a b := ⟨xa,xb⟩
  have h := ((hasDerivAt_sin (x-k.phase)).comp x ((hasDerivAt_id x).sub_const k.phase))
  have zero := (hasDerivAt_const x (0:ℝ)).congr_of_eventuallyEq (Filter.mem_of_superset (isOpen_Ioo.mem_nhds mem) (fun y hy => sinFlat y hy))
  have cosZero : cos (x-k.phase) = 0 := by simpa using h.unique zero
  simpa [sinFlat x mem,cosZero] using sin_sq_add_cos_sq (x-k.phase)

private theorem Anchor.image_interval (k : Anchor) :
    ∃ a b : ℝ, a < b ∧ Icc a b ⊆ range k.f := by
  have small : ∃ y, k.f y ≠ k.f 0 := by
    by_contra! same
    exact k.varies (a := 0) (b := 1) (by norm_num) (fun x _ => same x)
  obtain ⟨y,ne⟩ := small
  have cont : Continuous k.f := shift_continuous ..
  rcases lt_or_gt_of_ne ne with h | h
  · exact ⟨_,_,h,intermediate_value_univ y 0 cont⟩
  · exact ⟨_,_,h,intermediate_value_univ 0 y cont⟩

def vertical (k : Anchor) (p : ℝ × ℝ) : ℝ × ℝ := (p.1,p.2+k.f p.1)
def horizontal (k : Anchor) (p : ℝ × ℝ) : ℝ × ℝ := (p.1+k.f p.2,p.2)

/-- A lift commutes with both full-turn translations. If it is affine its
linear part therefore fixes both basis vectors. -/
def Equivariant (f : ℝ × ℝ → ℝ × ℝ) : Prop :=
  ∀ x y, f (x+2*π,y) = f (x,y) + (2*π,0) ∧ f (x,y+2*π) = f (x,y) + (0,2*π)

theorem vertical_equivariant (k : Anchor) : Equivariant (vertical k) := by
  intro x y
  have period := shift_periodic k.r k.phase x
  dsimp [vertical,Anchor.f]
  rw [period]
  constructor <;> ext <;> simp
  ring

theorem horizontal_equivariant (k : Anchor) : Equivariant (horizontal k) := by
  intro x y
  have period := shift_periodic k.r k.phase y
  dsimp [horizontal,Anchor.f]
  rw [period]
  constructor <;> ext <;> simp
  ring

theorem Equivariant.comp {f g} (hf : Equivariant f) (hg : Equivariant g) : Equivariant (g ∘ f) := by
  intro x y
  simpa [Function.comp_def,(hf x y).1,(hf x y).2,Prod.mk_add_mk,Prod.add_def] using hg (f (x,y)).1 (f (x,y)).2

theorem affine_translation (f : (ℝ × ℝ) →ᵃ[ℝ] (ℝ × ℝ)) (eq : Equivariant f) (p : ℝ × ℝ) :
    f p = p + f 0 := by
  let B := f.linear
  have add (z : ℝ × ℝ) : f z = B z + f 0 := by simpa using f.map_vadd 0 z
  have action := eq 0 0
  have base (v : ℝ × ℝ) (h : f ((2*π) • v) = f 0 + (2*π) • v) : B v = v := by
    rw [add,B.map_smul] at h
    have cancel : (2*π) • B v = (2*π) • v := add_right_cancel (h.trans (add_comm _ _))
    exact (smul_right_injective _ (mul_ne_zero two_ne_zero pi_ne_zero)) cancel
  have hor : B (1,0) = (1,0) := base _ (by simpa [show (0:ℝ × ℝ)=(0,0) from rfl] using action.1)
  have ver : B (0,1) = (0,1) := base _ (by simpa [show (0:ℝ × ℝ)=(0,0) from rfl] using action.2)
  have expand : p = p.1 • (1,0) + p.2 • (0,1) := by ext <;> simp
  rw [add]
  congr 1
  conv_lhs => rw [expand,B.map_add,B.map_smul,B.map_smul,hor,ver]
  exact expand.symm

def HasAffineLiftFormula (f : ℝ × ℝ → ℝ × ℝ) := ∃ g : (ℝ × ℝ) →ᵃ[ℝ] (ℝ × ℝ), ∀ p, g p = f p

private theorem constant_if_affine {f : ℝ × ℝ → ℝ × ℝ} (eq : Equivariant f) (aff : HasAffineLiftFormula f) :
    ∃ t : ℝ, ∀ x y, (f (x,y)).2 = y+t := by
  obtain ⟨g,h⟩ := aff
  have ge : Equivariant g := by intro x y; simpa only [h] using eq x y
  exact ⟨(g 0).2,fun x y => (congrArg Prod.snd (h (x,y)).symm).trans (congrArg Prod.snd (affine_translation g ge (x,y)))⟩

private theorem first_shift_nonconstant (k : Anchor) (t : ℝ) :
    ¬ ∀ x y : ℝ, y+k.f x = y+t := by
  intro constant
  exact k.varies (a := 0) (b := 1) (by norm_num) (fun x _ => by simpa using constant x 0)

private theorem third_shift_nonconstant (k j l : Anchor) (t : ℝ) :
    ¬ ∀ x y : ℝ, y+k.f x+l.f (x+j.f (y+k.f x)) = y+t := by
  intro constant
  obtain ⟨a,b,lt,cover⟩ := j.image_interval
  apply l.varies lt (t := t-k.f 0)
  intro z hz
  obtain ⟨v,hv⟩ := cover ⟨hz.1.le,hz.2.le⟩
  have h := constant 0 (v-k.f 0)
  simp only [sub_add_cancel,zero_add,hv] at h
  linarith

theorem nonaffine_one (k : Anchor) : ¬ HasAffineLiftFormula (vertical k) := by
  intro aff
  obtain ⟨_,h⟩ := constant_if_affine (vertical_equivariant k) aff
  exact first_shift_nonconstant k _ h

theorem nonaffine_two (k j : Anchor) : ¬ HasAffineLiftFormula (horizontal j ∘ vertical k) := by
  intro aff
  obtain ⟨_,h⟩ := constant_if_affine ((vertical_equivariant k).comp (horizontal_equivariant j)) aff
  exact first_shift_nonconstant k _ h

theorem nonaffine_three (k j l : Anchor) : ¬ HasAffineLiftFormula (vertical l ∘ horizontal j ∘ vertical k) := by
  intro aff
  obtain ⟨_,h⟩ := constant_if_affine (((vertical_equivariant k).comp (horizontal_equivariant j)).comp (vertical_equivariant l)) aff
  exact third_shift_nonconstant k j l _ h

theorem nonaffine_four (k j l m : Anchor) :
    ¬ HasAffineLiftFormula (horizontal m ∘ vertical l ∘ horizontal j ∘ vertical k) := by
  intro aff
  obtain ⟨_,h⟩ := constant_if_affine ((((vertical_equivariant k).comp (horizontal_equivariant j)).comp (vertical_equivariant l)).comp (horizontal_equivariant m)) aff
  exact third_shift_nonconstant k j l _ h

@[fun_prop] theorem vertical_continuous (k : Anchor) : Continuous (vertical k) :=
  continuous_fst.prodMk (continuous_snd.add ((shift_continuous _ _).comp continuous_fst))

@[fun_prop] theorem horizontal_continuous (k : Anchor) : Continuous (horizontal k) :=
  (continuous_fst.add ((shift_continuous _ _).comp continuous_snd)).prodMk continuous_snd

/-- All continuous lifts induce the same verdict about affinity. Apply covering
uniqueness to the coordinate differences, whose images are zero modulo a turn. -/
theorem nonaffine_every_lift {f g : ℝ × ℝ → ℝ × ℝ} (hf : Continuous f) (hg : Continuous g)
    (same : ∀ p, ((f p).1 : Angle) = (g p).1 ∧ ((f p).2 : Angle) = (g p).2)
    (nonaffine : ¬ HasAffineLiftFormula f) : ¬ HasAffineLiftFormula g := by
  have fixed {u v : (ℝ × ℝ) → ℝ} (hu : Continuous u) (hv : Continuous v)
      (same : ∀ p, (u p : Angle) = v p) (p : ℝ × ℝ) : u p-v p = u 0-v 0 :=
    (AddCircle.isCoveringMap_coe (2*π)).const_of_comp (hu.sub hv)
      (fun x y => by
        change ((u x-v x : ℝ) : Angle)=((u y-v y : ℝ) : Angle)
        simp only [Angle.coe_sub,same,sub_self]) p 0
  intro aff
  obtain ⟨A,hA⟩ := aff
  refine nonaffine ⟨(AffineEquiv.constVAdd ℝ (ℝ × ℝ) (f 0-g 0)).toAffineMap.comp A,fun p => ?_⟩
  change f 0-g 0+A p=f p
  rw [hA]
  apply Prod.ext
  · have h := fixed hf.fst hg.fst (fun p => (same p).1) p
    change (f 0).1-(g 0).1+(g p).1=(f p).1; linarith
  · have h := fixed hf.snd hg.snd (fun p => (same p).2) p
    change (f 0).2-(g 0).2+(g p).2=(f p).2; linarith

end
end RelationalCrypto.AngularSwing
