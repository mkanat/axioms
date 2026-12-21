import Mathlib.Analysis.Real.Sqrt
import Mathlib.Algebra.Order.BigOperators.GroupWithZero.Finset
import Mathlib.Tactic.Linarith
import Mathlib.Tactic.LinearCombination
import Mathlib.Tactic.Ring
import Mathlib.Tactic.FieldSimp
import Mathlib.Tactic.Positivity

/-! Finitely many simultaneous probes. Combine the radii of equal length
before forming the finite set. The physical assignment of source strengths,
the construction of the brackets from Similarity, and eventual termination
of the refinement are explained in the accompanying note. -/
set_option autoImplicit false
open Finset
noncomputable section
namespace Probes

/-- Weights for the signed, rescaled divided difference. -/
def W (s : Finset ℝ) (x : ℝ) := ∏ y ∈ s.erase x, y/(y-x)
def valAt (s : Finset ℝ) (f : ℝ → ℝ) := ∑ x ∈ s, W s x * f x

lemma drop (s : Finset ℝ) (f : ℝ → ℝ) (a : ℝ) (ha : a∈s) :
    a*valAt (s.erase a) f = ∑ x ∈ s, (a-x)*(W s x * f x) := by
  unfold valAt
  rw [Finset.mul_sum]
  have vanish : (a-a)*(W s a*f a)=0 := by ring
  rw [← sum_erase s (f:=fun x => (a-x)*(W s x * f x)) vanish]
  apply sum_congr rfl
  intro x hx
  have ⟨h,hx'⟩ := mem_erase.mp hx
  have h' : a ∈ s.erase x := mem_erase.mpr ⟨h.symm,ha⟩
  have e : (s.erase x).erase a=(s.erase a).erase x := by
    ext i
    simp only [mem_erase]
    tauto
  unfold W
  rw [← mul_prod_erase (s.erase x) (fun y => y/(y-x)) h', e]
  have := sub_ne_zero.mpr h.symm
  field_simp

lemma relate (s : Finset ℝ) (f : ℝ → ℝ) (a b : ℝ) (ha : a∈s) (hb : b∈s) :
    (a-b)*valAt s f=a*valAt (s.erase a) f-b*valAt (s.erase b) f := by
  rw [drop s f a ha,drop s f b hb,← sum_sub_distrib,valAt,mul_sum]
  apply sum_congr rfl
  intros
  ring

/-- Signed divided difference of inverse square, multiplied by the product
of all the radii. The measured radii are already distinct as members of s. -/
lemma exactValue (s : Finset ℝ) (pos : ∀ x∈s, 0<x) :
    valAt s (fun x => 1/x)=∑ x ∈ s, 1/x := by
  induction s using Finset.strongInductionOn with
  | _ s ih =>
    rcases s.eq_empty_or_nonempty with rfl | h
    · simp [valAt]
    obtain ⟨a,ha⟩ := h
    by_cases ht : 1<s.card
    · obtain ⟨b,hb,ne⟩ := Finset.exists_mem_ne ht a
      apply mul_left_cancel₀ (sub_ne_zero.mpr ne)
      rw [relate s _ b a hb ha,
        ih _ (erase_ssubset hb) (fun x hx => pos x (mem_of_mem_erase hx)),
        ih _ (erase_ssubset ha) (fun x hx => pos x (mem_of_mem_erase hx)),
        sum_erase_eq_sub hb,sum_erase_eq_sub ha]
      have pa := (pos a ha).ne'
      have pb := (pos b hb).ne'
      simp only [mul_sub, mul_one_div, div_self pa, div_self pb]
      ring
    have := Finset.card_pos.mpr (show s.Nonempty from ⟨a,ha⟩)
    obtain ⟨x,rfl⟩ := card_eq_one.mp (show s.card=1 by omega)
    simp [valAt,W]

def ampl (s : Finset ℝ) (x : ℝ) := ∏ y ∈ s.erase x, max 1 |y/(y-x)|

lemma amplification (s t : Finset ℝ) (h : t⊆s) (x : ℝ) :
    |W t x| ≤ ampl s x := by
  unfold W ampl
  rw [abs_prod]
  refine le_trans (prod_le_prod₀ (fun i _ => abs_nonneg _)
    (fun i _ => le_max_right (1:ℝ) |i/(i-x)|)) ?_
  have h' : t.erase x ⊆ s.erase x := by
    intro y hy
    exact mem_erase.mpr ⟨(mem_erase.mp hy).1,h (mem_erase.mp hy).2⟩
  exact prod_le_prod_of_subset_of_one_le₀ h'
    (fun _ _ => (zero_le_one.trans (le_max_left _ _))) (fun _ _ _ => le_max_left _ _)


/-- Certification needed before writing the new positions. f x is a
fraction of the separation per unit strength. -/
def Pass (s : Finset ℝ) (f : ℝ → ℝ) :=
  ∀ x ∈ s, ampl s x * |x^3*f x-1| ≤ 1/(1+x)

theorem everySubset (s t : Finset ℝ) (ht : t⊆s) (f : ℝ → ℝ) (hf : Pass s f)
    (m : ℝ) (hm : 0<m) (low : ∀ x∈t, m≤x) :
    |valAt t (fun x => x^2*f x) - (∑ x ∈ t, 1/x)| ≤
    1/(1+m)*(∑ x ∈ t, 1/x) := by
  have pos : ∀ x ∈ t, 0<x := fun x hx => hm.trans_le (low x hx)
  have eq := exactValue t pos
  conv_lhs => rw [← eq]
  unfold valAt
  rw [← sum_sub_distrib,mul_sum]
  apply (abs_sum_le_sum_abs _ _).trans
  apply sum_le_sum
  intro x hx
  have h := pos x hx
  have h1 := (mul_le_mul_of_nonneg_right (amplification s t ht x)
    (abs_nonneg (x^3*f x-1))).trans (hf x (ht hx))
  have h2 : 1/(1+x)≤1/(1+m) :=
    one_div_le_one_div_of_le (by linarith) (by linarith [low x hx])
  rw [← mul_sub,abs_mul,show x^2*f x-1/x=(x^3*f x-1)/x by field_simp,
    abs_div,abs_of_pos h,← mul_div_assoc, mul_one_div]
  exact div_le_div_of_nonneg_right (h1.trans h2) h.le

theorem goodSign (s t : Finset ℝ) (ht : t⊆s) (ne : t.Nonempty)
    (f : ℝ → ℝ) (hf : Pass s f) (m : ℝ) (hm : 0<m) (low : ∀ x∈t, m≤x) :
    0 < valAt t (fun x => x^2*f x) := by
  have p : 0 < ∑ x∈t, 1/x := sum_pos (fun x hx =>
    one_div_pos.mpr (hm.trans_le (low x hx))) ne
  have h := abs_le.mp (everySubset s t ht f hf m hm low)
  have h1 : 1/(1+m) < 1 := by rw [div_lt_iff₀ (by linarith : 0<1+m)]; linarith
  linarith [mul_lt_mul_of_pos_right h1 p]

/-- A bracket for each entry may be taken at a different stage. -/
lemma bracket (x l u : ℝ) (hl : 0≤l) (hx : l≤x) (hu : x≤u) (hp : 0<u) :
    |x^3*(1/u^3)-1| ≤ 1-(l/u)^3 := by
  have p : x^3≤u^3 := pow_le_pow_left₀ (hl.trans hx) hu 3
  have q : l^3≤x^3 := pow_le_pow_left₀ hl hx 3
  rw [mul_one_div,div_pow,abs_of_nonpos (sub_nonpos.mpr ((div_le_one (by positivity)).mpr p))]
  linarith [div_le_div_of_nonneg_right q (pow_nonneg hp.le 3)]

lemma oneFactor (x y u d : ℝ) (hy : 0 < y) (hu : y≤u)
    (hd : 0 < d) (hl : d≤|y-x|) :
    max 1 |y/(y-x)| ≤ max 1 (u/d) := by
  rw [abs_div,abs_of_pos hy]
  exact max_le_max le_rfl (div_le_div₀ (hy.le.trans hu) hu hd hl)

lemma certify (s : Finset ℝ) (x l : ℝ) (u d : ℝ → ℝ)
    (hp : ∀ y ∈ s, 0<y) (hx : x∈s) (hl : 0≤l) (hlx : l≤x)
    (hu : ∀ y∈s, y≤u y)
    (hd : ∀ y∈s.erase x, 0<d y ∧ d y≤|y-x|)
    (ok : (∏ y ∈ s.erase x, max 1 (u y/d y))*(1-(l/u x)^3) ≤ 1/(1+u x)) :
    ampl s x * |x^3*(1/(u x)^3)-1| ≤ 1/(1+x) := by
  have pp := hp x hx
  have h := hu x hx
  have bb := bracket _ _ _ hl hlx h (pp.trans_le h)
  have a : ampl s x≤∏ y∈s.erase x, max 1 (u y/d y) := by
    exact prod_le_prod₀ (fun _ _ => zero_le_one.trans (le_max_left _ _))
      (fun y hy => oneFactor x _ _ _ (hp y (mem_of_mem_erase hy))
        (hu y (mem_of_mem_erase hy)) (hd y hy).1 (hd y hy).2)
  have p : 0≤∏ y∈s.erase x, max 1 (u y/d y) :=
    prod_nonneg (fun _ _ => zero_le_one.trans (le_max_left _ _))
  exact (mul_le_mul a bb (abs_nonneg _) p).trans
    (ok.trans (one_div_le_one_div_of_le (by linarith) (by linarith)))


lemma one (x a : ℝ) :
    valAt {x} (fun y => y^2*a)=x^2*a := by simp [valAt,W]

lemma two (a b : ℝ) (h : a<b) (f : ℝ → ℝ) :
    valAt {a,b} (fun x => x^2*f x) =
      a*b*(a*f a - b*f b)/(b-a) := by
  have hv : a≠b := ne_of_lt h
  have hset : ({a,b} : Finset ℝ).erase b={a} := by rw [Finset.pair_comm]; simp [hv.symm]
  simp [valAt,W,hv,hset]
  have q : b-a≠0 := sub_ne_zero.mpr hv.symm
  rw [show a-b= -(b-a) by ring]
  field_simp
  ring

/-- Use t for the squared length of the difference of unit directions. -/
def distSq (a b t : ℝ) := (a-b)^2+a*b*t

lemma vector (u v a b e t : ℝ) (hu : 0≤u) (he : 0≤e) (ht : 0≤t)
    (ha : |a-u|≤e*u) (hb : |b-v|≤e*v)
    (hd : |(a-b)-(u-v)|≤e*|u-v|) :
    distSq (a-u) (b-v) t ≤ e^2 * distSq u v t := by
  have h := (sq_le_sq.mpr (show |(a-b)-(u-v)| ≤ |e * (|u-v|)| by
    rw [abs_of_nonneg (by positivity : 0≤e*|u-v|)]
    exact hd))
  rw [mul_pow,sq_abs] at h
  have p : (a-u)*(b-v)≤(e*u)*(e*v) := by
    apply le_trans (le_abs_self _)
    rw [abs_mul]
    exact mul_le_mul ha hb (abs_nonneg _) (mul_nonneg he hu)
  have q := mul_le_mul_of_nonneg_right p ht
  unfold distSq
  linarith

lemma balanced (x y m n a : ℝ) :
    m*(n*a*(y-x))+n*(m*a*(x-y))=0 := by ring

lemma torque (x y z w m n a : ℝ) :
    m*(x*(n*a*(w-y))-y*(n*a*(z-x))) +
    n*(z*(m*a*(y-w))-w*(m*a*(x-z)))=0 := by ring
end Probes
