import Mathlib.NumberTheory.Real.Irrational
import Mathlib.Topology.Order.IntermediateValue
import Mathlib.Analysis.Real.Sqrt
import Mathlib.Tactic.FieldSimp
import Mathlib.Tactic.Linarith
import Mathlib.Tactic.LinearCombination
import Mathlib.Tactic.Positivity
import Mathlib.Tactic.Ring

/-! A finite run of comparisons with rational cuts cannot decide a switch
at an irrational input. The two-history reduction of Similarity operations
to these comparisons is explained separately in the note. -/
set_option autoImplicit false
noncomputable section
namespace Cut
open Set Filter Topology

inductive Command (S : Type) where
  | finish (b : Bool)
  | test (q : ℚ) (low tie high : S)

variable {S : Type}

/-- Arbitrary state set. Runs at different inputs may have unbounded length. -/
inductive Run (f : S → Command S) (x : ℝ) : S → Bool → Prop where
  | finish {s b} : f s = .finish b → Run f x s b
  | low {s b q l m h} : f s = .test q l m h → x < q → Run f x l b → Run f x s b
  | tie {s b q l m h} : f s = .test q l m h → x = q → Run f x m b → Run f x s b
  | high {s b q l m h} : f s = .test q l m h → (q:ℝ) < x → Run f x h b → Run f x s b

theorem around {f : S → Command S} {x : ℝ} {s : S} {b : Bool}
    (irr : Irrational x) (run : Run f x s b) :
    ∀ᶠ y in 𝓝 x, Run f y s b := by
  induction run with
  | finish hs => exact Eventually.of_forall fun _ => Run.finish hs
  | low hs hx _ ih =>
    filter_upwards [gt_mem_nhds hx, ih] with y hy ry
    exact Run.low hs hy ry
  | tie hs hx _ _ => exact (irr.ne_rat _ hx).elim
  | high hs hx _ ih =>
    filter_upwards [lt_mem_nhds hx, ih] with y hy ry
    exact Run.high hs hy ry

/-- One actual question at the latest mark can test an arbitrary
positive rational cut using perpendicular positions. -/
theorem perpendicular (p q x : ℝ) :
    ((q+1)^2*x+(p-1)^2)-((q-1)^2*x+(p+1)^2) = 4*(q*x-p) := by ring

theorem rationalBlend (a b u v : ℚ) (x : ℝ) (irr : Irrational x)
    (hab : a ≠ b)
    (h : ((b:ℝ)-x)*u + (x-(a:ℝ))*v = 0) : u=0 ∧ v=0 := by
  by_cases huv : u=v
  · subst v
    have heq : (b:ℝ)-(a:ℝ) ≠ 0 := sub_ne_zero.mpr (by exact_mod_cast Ne.symm hab)
    have hu : (u:ℝ)=0 := (mul_eq_zero.mp (show ((b:ℝ)-a)*(u:ℝ)=0 by linarith)).resolve_left heq
    exact ⟨by exact_mod_cast hu,by exact_mod_cast hu⟩
  · exfalso
    apply irr.ne_rat ((a*v-b*u)/(v-u))
    push_cast
    have hn : (v:ℝ)-u ≠ 0 := sub_ne_zero.mpr (by exact_mod_cast Ne.symm huv)
    rw [eq_div_iff hn]
    linarith

def k (n x : ℝ) : ℝ := (4*n^2+1)*x+8*n*√x-4*(4*n^2-1)
def strength (n : ℝ) : ℝ := (4*n^2-1)/(n*(4*n^2+1))
def score (n x : ℝ) : ℝ := 1-x/4-strength n/√x*(1+x/4)

theorem factor (n x : ℝ) (hn : 2 ≤ n) (hx : 1 ≤ x) :
    4*n*(4*n^2+1)*√x*score n x = -(n*√x-1)*k n x := by
  have hs := Real.sq_sqrt (by linarith : 0 ≤ x)
  have hn' : 0 < n := by linarith
  have hx' : 0 < x := by linarith
  unfold score strength k
  have hdiv : n*(4*n^2+1)*strength n = (4*n^2-1) := by
    unfold strength
    exact mul_div_cancel₀ _ (by positivity)
  have hpos : √x ≠ 0 := by positivity
  have hc := div_mul_cancel₀ (strength n) hpos
  unfold strength at hdiv hc
  linear_combination - (4*n^2+1)*n*(4+x)*hc - (4+x)*hdiv + 8*n^2*hs

theorem order (n : ℝ) (hn : 2 ≤ n) {x y : ℝ} (h : x < y) :
    k n x < k n y := by
  have hn' : 0 < n := by linarith
  have hs := mul_le_mul_of_nonneg_left (Real.sqrt_le_sqrt h.le) (show 0 ≤ 8*n by positivity)
  have ht := mul_lt_mul_of_pos_left h (show 0 < 4*n^2+1 by positivity)
  unfold k
  linarith

def rad (n : ℕ) := (4*n^2)^2+(4*n^2-1)

theorem radical (n : ℕ) (hn : 2 ≤ n) : Irrational √(rad n:ℝ) := by
  apply irrational_sqrt_natCast_iff.mpr
  rintro ⟨m,hm⟩
  unfold rad at hm
  have big : 1 < 4*n^2 := by nlinarith
  have low : (4*n^2)^2 < m*m := by omega
  have high : m*m < (4*n^2+1)^2 := by nlinarith [show 4*n^2-1 ≤ 4*n^2 by omega]
  rcases le_or_gt m (4*n^2) with h | h
  · nlinarith
  · nlinarith [Nat.succ_le_of_lt h]

theorem cutoff (n : ℕ) (hn : 2 ≤ n) :
    ∃ x ∈ Ioo (1:ℝ) 4, k n x = 0 ∧ Irrational x := by
  have h : (2:ℝ) ≤ n := by exact_mod_cast hn
  have h1 : k n 1 < 0 := by unfold k; rw [Real.sqrt_one]; nlinarith
  have h4 : 0 < k n 4 := by
    have hsq := Real.sqrt_sq (by norm_num : (0:ℝ) ≤ 2)
    norm_num at hsq
    unfold k
    rw [hsq]
    nlinarith
  have cont : Continuous (k n) := by unfold k; fun_prop
  obtain ⟨x,hx,hk⟩ := intermediate_value_Ioo (by norm_num : (1:ℝ) ≤ 4)
    cont.continuousOn (show (0:ℝ) ∈ Ioo (k n 1) (k n 4) from ⟨h1,h4⟩)
  refine ⟨x,hx,hk,?_⟩
  have hp : 0 < x := lt_trans zero_lt_one hx.1
  have nn : (0:ℝ) < n := by linarith
  have hs := Real.sq_sqrt hp.le
  have hid : √(rad n:ℝ) = ((4*(n:ℝ)^2+1)*√x/2+2*n) := by
    have hr : (rad n:ℝ) = (4*(n:ℝ)^2)^2+(4*(n:ℝ)^2-1) := by
      unfold rad
      rw [Nat.cast_add,Nat.cast_sub (by nlinarith : 1 ≤ 4*n^2)]
      push_cast
      rfl
    rw [hr]
    unfold k at hk
    have hsq : (4*(n:ℝ)^2)^2+(4*(n:ℝ)^2-1) =
        ((4*(n:ℝ)^2+1)*√x/2+2*n)^2 := by
      linear_combination -((4*(n:ℝ)^2+1)/4)*hk - ((4*(n:ℝ)^2+1)^2/4)*hs
    rw [hsq,Real.sqrt_sq (by positivity)]
  intro hr
  obtain ⟨r,hr⟩ := hr
  have he : √x = ((4*(4*(n:ℚ)^2-1)-(4*(n:ℚ)^2+1)*r)/(8*(n:ℚ)) : ℚ) := by
    push_cast
    rw [hr,eq_div_iff (by positivity)]
    unfold k at hk
    linarith
  apply (radical n hn).ne_rat
    ((4*(n:ℚ)^2+1)*((4*(4*(n:ℚ)^2-1)-(4*(n:ℚ)^2+1)*r)/(8*(n:ℚ)))/2+2*n)
  rw [hid,he]
  push_cast
  rfl

theorem signs (n : ℕ) (hn : 2 ≤ n) (x : ℝ) (hx : 1 < x) :
    (0 < score n x ↔ k n x < 0) ∧ (score n x < 0 ↔ 0 < k n x) := by
  have h : (2:ℝ) ≤ n := by exact_mod_cast hn
  have nn : (0:ℝ) < n := by linarith
  have hp : 0 < x := by linarith
  have hr : 1 < √x := by
    simpa using Real.sqrt_lt_sqrt zero_le_one hx
  have ha : 0 < 4*(n:ℝ)*(4*(n:ℝ)^2+1)*√x := by positivity
  have hb : (n:ℝ)*√x-1 > 0 := by nlinarith
  have f := factor _ x h hx.le
  rw [neg_mul] at f
  constructor <;> constructor <;> intro hz <;> nlinarith

/-- Even an arbitrary answer is permitted at equality. -/
theorem impossible (n : ℕ) (hn : 2 ≤ n) (f : S → Command S) (s : S)
    (all : ∀ x ∈ Ioo (1:ℝ) 4, ∃ b, Run f x s b)
    (yes : ∀ x ∈ Ioo (1:ℝ) 4, 0 < score n x → ∀ b, Run f x s b → b = true)
    (no : ∀ x ∈ Ioo (1:ℝ) 4, score n x < 0 → ∀ b, Run f x s b → b = false) :
    False := by
  obtain ⟨x,hx,hk,hi⟩ := cutoff n hn
  obtain ⟨b,run⟩ := all x hx
  have e : { y | y ∈ Ioo (1:ℝ) 4 ∧ Run f y s b } ∈ 𝓝 x :=
    inter_mem (Ioo_mem_nhds hx.1 hx.2) (around hi run)
  obtain ⟨l,r,⟨hl,hr⟩,inc⟩ := mem_nhds_iff_exists_Ioo_subset.mp e
  obtain ⟨u,hlu,hux⟩ := exists_between hl
  obtain ⟨v,hxv,hvr⟩ := exists_between hr
  obtain ⟨hu,ru⟩ := inc (show u ∈ Ioo l r from ⟨hlu,hux.trans hr⟩)
  obtain ⟨hv,rv⟩ := inc (show v ∈ Ioo l r from ⟨hl.trans hxv,hvr⟩)
  have h : (2:ℝ) ≤ n := by exact_mod_cast hn
  have ht := yes u hu ((signs n hn _ hu.1).1.mpr ((order n h hux).trans_eq hk)) b ru
  have hf := no v hv ((signs n hn _ hv.1).2.mpr (hk ▸ order n h hxv)) b rv
  exact Bool.false_ne_true (hf.symm.trans ht)

/-- A chord in squared distance. Set d=0 for reciprocal radius or
use d=twice the source strength for the limiting squared speed. -/
def chord (n d x : ℝ) := 1/(n+d) - (x-n^2)/((n+d)*(n+1+d)*(2*n+1))

theorem chordError (n d r : ℝ)
    (hn : 1 ≤ n) (hd : 0 ≤ d) (hr : n ≤ r) :
    (r+d)*chord n d (r^2)-1 =
    ((r-n)*(n+1-r)*(r+2*n+1+d))/((n+d)*(n+1+d)*(2*n+1)) := by
  have pn : 0 < n := by linarith
  have pr : 0 < r := by linarith
  unfold chord
  field_simp
  ring

theorem bracket (n d r : ℝ) (hn : 1 ≤ n) (hd : 0 ≤ d)
    (hr : n ≤ r) (hu : r ≤ n+1) :
    0 ≤ (r+d)*chord n d (r^2)-1 ∧
    (r+d)*chord n d (r^2)-1 ≤ 3/(8*n^2) := by
  have pn : 0 < n := by linarith
  have pr : 0 < r := by linarith
  have u := sub_nonneg.mpr hr
  have v := sub_nonneg.mpr hu
  rw [chordError n d r hn hd hr]
  constructor
  · positivity
  rw [div_le_div_iff₀ (by positivity) (by positivity)]
  have q : (r-n)*(n+1-r) ≤ 1/4 := by nlinarith [sq_nonneg (r-n-1/2)]
  calc
    _ ≤ 1/4*(r+2*n+1+d)*(8*n^2) :=
      mul_le_mul_of_nonneg_right (mul_le_mul_of_nonneg_right q (by positivity)) (by positivity)
    _ ≤ 1/4*(3*n+2+d)*(8*n^2) :=
      mul_le_mul_of_nonneg_right (mul_le_mul_of_nonneg_left (by linarith) (by norm_num))
        (by positivity)
    _ ≤ 3*((n+d)*(n+1+d)*(2*n+1)) := by
      linarith [show 0 ≤ 5*n^2+3*n+10*n^2*d+12*n*d+3*d+6*n*d^2+3*d^2 by positivity]

theorem localForce (M x y k : ℝ) (hM : 0 < M) (hx : 0 < x) (hxy : x < y)
    (hk : 0 < k) :
    -k*y < -k*x ∧ -M/x^2 < -M/y^2 := by
  have hy : 0 < y := by linarith
  refine ⟨by nlinarith, ?_⟩
  rw [div_lt_div_iff₀ (by positivity) (by positivity)]
  nlinarith [mul_pos hM (show 0 < y^2-x^2 by nlinarith)]


end Cut
