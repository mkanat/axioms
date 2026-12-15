import RelationalSpace.Proportions.Eudoxus
import RelationalCrypto.Observer.Similarity
import RelationalCrypto.Models.GeneratedReconstruction
import RelationalCrypto.Models.Communication

open RelationalSpace

namespace RelationalCrypto.Similarity
open Intersections AffineCollapse QuadraticTower

private def triangle (a b : Pair ℝ) (ne : a ≠ b) : Triangle ℝ :=
  ⟨a,diff b a,diff (firstTip a b) a,tip_off_line ne⟩

private theorem tip_coords {A : Arithmetic C} (I : Interpretation A) (a b : Pair C) (pos : Bool) :
    coords I (tip A a b pos) = if pos then firstTip (coords I a) (coords I b)
      else secondTip (coords I a) (coords I b) := by
  cases pos <;> simp [tip,sub,I.add,I.neg,firstTip,secondTip,coords,delta,diff,sub_eq_add_neg] <;> ring

private theorem tip_ties (a b : Pair ℝ) :
    distanceSq (firstTip a b) a = distanceSq a b ∧ distanceSq (firstTip a b) b = distanceSq a b := by
  constructor <;> dsimp [distanceSq,firstTip,form,diff] <;> ring

/-- The two distance constraints give exactly the two equilateral tips. The
orientation bit selects one, including for a rotation followed by reflection. -/
theorem equilateral_oriented (a b x : Pair ℝ) (ne : a ≠ b)
    (left : distanceSq x a = distanceSq a b) (right : distanceSq x b = distanceSq a b) :
    x = if 0 < det (diff b a) (diff x a) then firstTip a b else secondTip a b := by
  let t := triangle a b ne
  let p := t.read x
  have placed : t.place p = x := t.place_read x
  let D := form (diff b a)
  have positive : 0 < D := dir_pos ne
  have hL : distanceSq (t.place p) a = D * (p.1^2+p.1*p.2+p.2^2) := by
    dsimp [t,triangle,Triangle.place,D,firstTip,distanceSq,form,diff]; ring
  have hR : distanceSq (t.place p) b = D * ((p.1-1)^2+(p.1-1)*p.2+p.2^2) := by
    dsimp [t,triangle,Triangle.place,D,firstTip,distanceSq,form,diff]; ring
  have base : distanceSq a b = D := by dsimp [distanceSq,D,diff,form]; ring
  rw [placed,left,base] at hL
  rw [placed,right,base] at hR
  have cancel (v : ℝ) (eq : D = D*v) : v = 1 :=
    mul_left_cancel₀ positive.ne' (eq.symm.trans (mul_one D).symm)
  have l := cancel _ hL
  have r := cancel _ hR
  have axis : p.1 = (1-p.2)/2 := by linarith only [l,r]
  rw [axis] at l
  have sign := mul_eq_zero.mp (show (p.2-1)*(p.2+1) = 0 by nlinarith only [l])
  have orient : det (diff b a) (diff x a) = D*p.2 := by
    rw [← placed]; dsimp [t,triangle,Triangle.place,firstTip,det,diff,D,form]; ring
  rcases sign with h | h
  · have y : p.2 = 1 := by linarith
    rw [orient,y,mul_one,ite_eq_left positive,← placed]
    ext <;> dsimp [t,triangle,Triangle.place,diff] <;> rw [axis,y] <;> ring
  · have y : p.2 = -1 := by linarith
    rw [orient,y,ite_eq_right (by linarith),← placed]
    ext <;> dsimp [t,triangle,Triangle.place,diff,firstTip,secondTip] <;> rw [axis,y] <;> ring

variable {S : Set (Pair ℝ)}
/-- Squared distances express a single positive similarity scale in the
verification model. The record procedure obtains its inverse from the two bases. -/
def Scales (f : S → S) (k : ℝ) := ∀ x y : S, distanceSq (f x) (f y) = k * distanceSq x y

theorem scales_comp {f g : S → S} {j k : ℝ} (hf : Scales f j) (hg : Scales g k) :
    Scales (g ∘ f) (k*j) := by
  intro a b
  simp only [Function.comp_apply,hg (f a) (f b),hf a b,mul_assoc]

theorem isometry_scales (f : S → S)
    (preserve : ∀ a b, (domainComparison S).Congruent (f a,f b) (a,b)) : Scales f 1 := by
  intro a b
  have eq := (domain_congruent ..).mp (preserve a b)
  rw [← euclidean_dist_sq,← euclidean_dist_sq,eq,one_mul]

private noncomputable def length (x y : S) := dist (euclidean x) (euclidean y)

/-- Proportions in space §4.3 are between positive segments. A similitude carries
them to positive segments in the same Eudoxean ratios. A single distinct
known pair sets the common scale, including for comparisons to a zero segment. -/
theorem eudoxus_scales (f : S → S) (a b : S) (ab : a ≠ b) (imageBase : f a ≠ f b)
    (preserve : ∀ x y : S, x ≠ y → Eudoxus.SameRatio (dist (euclidean x) (euclidean y))
      (dist (euclidean a) (euclidean b)) (dist (euclidean (f x)) (euclidean (f y)))
      (dist (euclidean (f a)) (euclidean (f b)))) : ∃ k, 0 < k ∧ Scales f k := by
  have pos (p q : S) (h : p ≠ q) : 0 < length p q :=
    dist_pos.mpr (fun eq => h (Subtype.ext (euclidean_injective eq)))
  have D := pos a b ab
  have D' := pos (f a) (f b) imageBase
  have inj : Function.Injective f := by
    intro x y same
    by_contra xy
    obtain ⟨n,hn⟩ := exists_nat_gt (length a b / length x y)
    have bigger := (div_lt_iff₀ (pos x y xy)).mp hn
    have nn : 0 < n := by
      by_contra! zero
      have : n = 0 := Nat.eq_zero_of_le_zero zero
      simp [this] at bigger
      linarith
    have included := (preserve x y xy n 1 nn (by decide)).2.mp (by simpa [length] using bigger.le)
    simp [same] at included
    exact imageBase (Subtype.ext (euclidean_injective included))
  refine ⟨(length (f a) (f b) / length a b)^2, sq_pos_of_pos (div_pos D' D), ?_⟩
  intro x y
  by_cases xy : x = y
  · simp [xy,distanceSq,form,diff]
  have ratio := (Eudoxus.archimedean_sameRatio_iff (pos _ _ xy) D (pos _ _ (inj.ne xy)) D').mp (preserve x y xy)
  have eq : length (f x) (f y) = length (f a) (f b) / length a b * length x y := by
    field_simp [D.ne',D'.ne'] at ratio ⊢
    linarith only [ratio]
  rw [← euclidean_dist_sq, ← euclidean_dist_sq]
  exact (congrArg (fun t : ℝ => t^2) eq).trans (mul_pow ..)

theorem recover_spec (closed : Closed S) (s : Frame M) (inside : s.domain ⊆ S)
    (f : S → S) (k : ℝ) (positive : 0 < k) (scales : Scales f k)
    (a b c d target : s.Point) (ab : a ≠ b) (m : S) :
    let here (p : s.Point) : S := ⟨s.pos p,inside ⟨p,rfl⟩⟩
    let baseNe := fun eq => ab (s.unique eq)
    let third : S := ⟨firstTip (s.pos a) (s.pos b),
      (tips_mem closed (here a).property (here b).property baseNe).1⟩
    let orientation := decide (0 < det (diff (s.pos d) (s.pos c)) (diff (f third) (s.pos c)))
    f (here a) = here c → f (here b) = here d → f m = here target →
    ∃ out, recover s.ops s.catalog a b c d target orientation = some out ∧
      coords s.interp (out.stage.address out.point) = m.val := by
  classical
  intro here ne third orientation fa fb targetEq
  let L := distanceSq (s.pos a) (s.pos b)
  let D := distanceSq (s.pos c) (s.pos d)
  have lpos : 0 < L := dir_pos (Ne.symm ne)
  have base : D = k*L := by simpa only [fa,fb] using scales (here a) (here b)
  have dpos : 0 < D := base.trans_gt (mul_pos positive lpos)
  have cd : s.pos c ≠ s.pos d := by
    intro eq; change 0 < distanceSq (s.pos c) (s.pos d) at dpos; simp [eq,distanceSq,form,diff] at dpos
  obtain ⟨ta,tb⟩ := tip_ties (s.pos a) (s.pos b)
  have image : (f third).val = if orientation then firstTip (s.pos c) (s.pos d) else secondTip (s.pos c) (s.pos d) := by
    simp only [orientation,decide_eq_true_eq]
    apply equilateral_oriented _ _ _ cd
    · change distanceSq (f third) (here c) = D
      rw [← fa,scales,base]; exact congrArg (k * ·) ta
    · change distanceSq (f third) (here d) = D
      rw [← fb,scales,base]; exact congrArg (k * ·) tb
  have radius (p : S) : distanceSq (s.pos target) (f p) * (L*D⁻¹) = distanceSq m p := by
    change distanceSq (here target) (f p) * _ = _
    rw [← targetEq,scales,base]; field_simp [positive.ne',lpos.ne']
  let factor := s.ops.mul (separation s.ops (s.catalog.address a) (s.catalog.address b))
    (s.ops.inv (separation s.ops (s.catalog.address c) (s.catalog.address d)))
  let r := fun center => s.ops.mul (separation s.ops (s.catalog.address target) center) factor
  have transferred (center : Pair s.Coeff) (p : S) (atCenter : coords s.interp center = (f p).val) :
      s.interp.val (r center) = distanceSq m p := by
    simpa only [r,factor,s.interp.mul,s.interp.inv,separation_val,atCenter,L,D,Frame.pos,Function.comp_apply] using radius p
  have thirdPos : coords s.interp (tip s.ops (s.catalog.address a) (s.catalog.address b) true) = third.val := by
    simp [tip_coords,third,Frame.pos]
  obtain ⟨answer,found,atAnswer⟩ := Communication.locate_exact s.interp
    (s.catalog.address a) (s.catalog.address b) (tip s.ops (s.catalog.address a) (s.catalog.address b) true)
    (r (s.catalog.address c)) (r (s.catalog.address d))
    (r (tip s.ops (s.catalog.address c) (s.catalog.address d) orientation)) m.val
    (thirdPos ▸ tip_off_line ne)
    (transferred _ (here a) (by rw [fa]; rfl)) (transferred _ (here b) (by rw [fb]; rfl))
    (by rw [thirdPos]; apply transferred _ third; exact (tip_coords ..).trans image.symm)
  refine ⟨_,?_,(Catalog.insert_spec (coords s.interp) _ (same_iff s.interp) _ answer s.unique).2.2.trans atAnswer⟩
  dsimp only [recover]
  dsimp only [r,factor] at found
  rw [found]; rfl

end RelationalCrypto.Similarity
