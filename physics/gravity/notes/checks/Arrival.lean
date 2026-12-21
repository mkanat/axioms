import Mathlib.Analysis.Real.Sqrt
import Mathlib.Topology.Order.Basic
import Mathlib.Tactic.Linarith
import Mathlib.Tactic.LinearCombination
import Mathlib.Tactic.Ring
import Mathlib.Tactic.FieldSimp
import Mathlib.Tactic.Positivity

/-! Whole-mark allocation of phase. A readout E n f is an average of f(j)
over whole lags j at scale 2^n. Assume normalized linear monotone readout,
the subdivision relation and vanishing mean absolute error at large scale. -/
noncomputable section
set_option autoImplicit false
namespace Arrival
open Filter Topology

def roof (a z : ℝ) := max 0 (a-|z|)

lemma odd (z a : ℤ) (h : 0 < a) :
    roof (2*a) (2*z+1) = roof a z + roof a (z+1) := by
  have ha : (0:ℝ) < a := by exact_mod_cast h
  unfold roof
  by_cases h₁ : z < -a
  · have p : (z:ℝ)+1 ≤ -a := by exact_mod_cast (show z+1 ≤ -a by omega)
    rw [abs_of_nonpos (by linarith : 2*(z:ℝ)+1 ≤ 0),
      abs_of_nonpos (by linarith : (z:ℝ) ≤ 0),
      abs_of_nonpos (by linarith : (z:ℝ)+1 ≤ 0)]
    repeat' rw [max_eq_left (by linarith)]
    ring
  have p : -(a:ℝ) ≤ z := by exact_mod_cast le_of_not_gt h₁
  by_cases h₂ : z < 0
  · have v : (z:ℝ)+1 ≤ 0 := by exact_mod_cast (show z+1 ≤ 0 by omega)
    rw [abs_of_nonpos (by linarith : 2*(z:ℝ)+1 ≤ 0),
      abs_of_nonpos (by linarith : (z:ℝ) ≤ 0), abs_of_nonpos v]
    repeat' rw [max_eq_right (by linarith)]
    ring
  have u : (0:ℝ) ≤ z := by exact_mod_cast le_of_not_gt h₂
  rw [abs_of_nonneg (by linarith : 0 ≤ 2*(z:ℝ)+1), abs_of_nonneg u,
    abs_of_nonneg (by linarith : 0 ≤ (z:ℝ)+1)]
  by_cases h₃ : z < a
  · have w : (z:ℝ)+1 ≤ a := by exact_mod_cast (show z+1 ≤ a by omega)
    repeat' rw [max_eq_right (by linarith)]
    ring
  · have w : (a:ℝ) ≤ z := by exact_mod_cast le_of_not_gt h₃
    repeat' rw [max_eq_left (by linarith)]
    ring

def sample (a i j : ℕ) := roof a ((j:ℝ)-a*i) / a

def splitLag (f : ℕ → ℝ) (j : ℕ) := (f (j/2)+f ((j+1)/2))/2

lemma splitSample (a i : ℕ) (h : 0 < a) :
    splitLag (sample a i) = sample (2*a) i := by
  funext j
  obtain ⟨k,hk⟩ : ∃ k : ℕ, j=2*k ∨ j=2*k+1 := ⟨j/2, by omega⟩
  rcases hk with rfl|rfl
  · have p : (2*k)/2=k := by omega
    have q : (2*k+1)/2=k := by omega
    simp only [splitLag,p,q,sample,roof]
    push_cast
    rw [mul_assoc, ← mul_sub, abs_mul, abs_of_pos (by norm_num : (0:ℝ) < 2),
      ← mul_sub]
    have hmul (r : ℝ) : 2*max 0 r = max 0 (2*r) := by
      rw [mul_max_of_nonneg _ _ (by norm_num : (0:ℝ) ≤ 2),mul_zero]
    rw [← hmul]
    ring
  · have p : (2*k+1)/2=k := by omega
    have q : (2*k+1+1)/2=k+1 := by omega
    have hs := odd ((k:ℤ)-a*i) a (by exact_mod_cast h)
    push_cast at hs
    simp only [splitLag,p,q,sample]
    push_cast
    rw [show 2*(k:ℝ)+1-2*a*i=2*((k:ℝ)-a*i)+1 by ring,
      hs, show (k:ℝ)+1-a*i=(k:ℝ)-a*i+1 by ring]
    ring

lemma unitSample (i : ℕ) : sample 1 i = fun j => if j=i then 1 else 0 := by
  funext j
  simp only [sample,roof,Nat.cast_one,one_mul,div_one]
  split
  · rename_i h
    simp [h]
  · rename_i h
    apply max_eq_left
    rcases lt_or_gt_of_ne h with h|h
    · have p : (j:ℝ)+1 ≤ i := by exact_mod_cast (show j+1 ≤ i by omega)
      rw [abs_of_nonpos (by linarith : (j:ℝ)-i ≤ 0)]
      linarith
    · have p : (i:ℝ)+1 ≤ j := by exact_mod_cast (show i+1 ≤ j by omega)
      rw [abs_of_nonneg (by linarith : 0 ≤ (j:ℝ)-i)]
      linarith

lemma nearby (x y : ℝ) :
    |roof 1 x-roof 1 y| ≤ |x-y| := by
  apply (abs_max_sub_max_le_max _ _ _ _).trans
  rw [sub_self, abs_zero]
  apply max_le (abs_nonneg _)
  rw [show 1-|x|-(1-|y|)=|y|-|x| by ring, abs_le]
  have p := abs_sub_abs_le_abs_sub y x
  rw [abs_sub_comm y x] at p
  exact ⟨by linarith [abs_sub_abs_le_abs_sub x y],p⟩

lemma scaled (a i j : ℕ) (h : 0 < a) (r : ℝ) :
    |sample a i j-roof 1 (r-i)| ≤ |(j:ℝ)/a-r| := by
  have p : 0 < (a:ℝ) := by exact_mod_cast h
  have hmul (x : ℝ) : a*max 0 x = max 0 (a*x) := by
    rw [mul_max_of_nonneg _ _ p.le,mul_zero]
  have hs : sample a i j = roof 1 ((j:ℝ)/a-i) := by
    unfold sample roof
    have hprod := abs_mul (a:ℝ) ((j:ℝ)/a-i)
    rw [abs_of_pos p] at hprod
    rw [div_eq_iff p.ne',mul_comm _ (a:ℝ),hmul,mul_sub,mul_one,
      ← hprod]
    rw [mul_sub,mul_div_cancel₀ _ p.ne']
  rw [hs,← sub_sub_sub_cancel_right ((j:ℝ)/a) r (i:ℝ)]
  exact nearby _ _

theorem whole (E : ℕ → (ℕ → ℝ) →ₗ[ℝ] ℝ)
    (mono : ∀ n, Monotone (E n)) (unit : ∀ n x, E n (fun _ => x) = x)
    (stretch : ∀ n f, E n f=E (n+1) (splitLag f))
    (r : ℝ) (concentrate : Tendsto (fun n : ℕ =>
      E n (fun j => |(j:ℝ)/2^n-r|)) atTop (𝓝 0)) (i : ℕ) :
    E 0 (fun j => if j=i then 1 else 0) = roof 1 (r-i) := by
  let v := E 0 (fun j => if j=i then 1 else 0)
  let c := roof 1 (r-i)
  have atScale (n : ℕ) : v=E n (sample (2^n) i) := by
    induction n with
    | zero => simp [unitSample,v]
    | succ n ih =>
      rw [ih,stretch,splitSample _ _ (by positivity),pow_succ']
  have hb (n : ℕ) : |v-c| ≤ E n (fun j => |(j:ℝ)/2^n-r|) := by
    rw [atScale n,← unit n c,← map_sub]
    let f := sample (2^n) i - fun _ => c
    let g := fun j : ℕ => |(j:ℝ)/2^n-r|
    have hh (j : ℕ) : |f j| ≤ g j := by
      simpa [f,c,g] using scaled (2^n) i j (by positivity) r
    rw [abs_le]
    constructor
    · rw [← map_neg]
      exact mono n (fun j => (abs_le.mp (hh j)).1)
    · exact mono n (fun j => (abs_le.mp (hh j)).2)
  exact sub_eq_zero.mp (abs_nonpos_iff.mp (ge_of_tendsto' concentrate hb))

end Arrival
namespace Arrival
noncomputable section

/-- Endpoint change of a signed square as the receiver moves. -/
def along (a m s u : ℝ) := a+(m-a-s)*u+s*u^2

lemma mixed (a b m n c s u : ℝ) :
    (along a m s u-along b n s u+c)/2 =
      (a-b+c)/2+((m-n-a+b)/2)*u := by
  unfold along
  ring

def Q (p q c a m s u : ℝ) := (p+q*u)^2-c*along a m s u

lemma joins (p q c a m s u v f : ℝ) :
    Q p q c a m s ((1-f)*u+f*v) =
      (1-f)*Q p q c a m s u + f*Q p q c a m s v -
      f*(1-f)*(q^2-c*s)*(v-u)^2 := by
  unfold Q along
  ring

/-- The triangle identity applies on the clipped segment as well. -/
lemma sides (p q c a m s u v w r x y f : ℝ)
    (h : w^2=q^2-c*s)
    (hr : r^2=Q p q c a m s u)
    (hx : x^2=Q p q c a m s ((1-f)*u+f*v))
    (hy : y^2=Q p q c a m s v) :
    let l := w*(v-u)
    l*x^2=(1-f)*l*r^2+f*l*y^2-((1-f)*l)*(f*l)*l := by
  dsimp
  rw [hr,hx,hy,joins]
  linear_combination f*(1-f)*w*(v-u)^3*h

/-- In simultaneous transverse and longitudinal coordinates of the
source, q^2 - c s is the scaled squared spatial velocity. -/
lemma speed (d h j : ℝ) :
    (1-d*h)^2-(1-d^2)*(1-h^2-j^2)=(h-d)^2+(1-d^2)*j^2 := by ring

lemma stationary (r : ℝ) (j : ℕ) :
    Q j 1 1 (j^2-r^2) (((j:ℝ)+1)^2-r^2) 1 = fun _ => r^2 := by
  funext u
  unfold Q along
  ring

lemma receding (u : ℝ) :
    Q 2 1 1 (4-(11/5)^2) (9-(14/5)^2) (16/25) u = ((11+3*u)/5)^2 := by
  unfold Q along
  ring

end
end Arrival
