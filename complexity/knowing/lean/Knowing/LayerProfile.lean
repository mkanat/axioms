import Knowing.AdaptiveEncoder

/-! # Choosing the two integer parameters of a code -/

noncomputable section
namespace Knowing.Encoder
open Finset
open scoped Classical

variable {q K : ℝ} {g t : ℕ}

theorem select_height (hq : 1 ≤ q) (hk : 1 ≤ K) :
    ∃ t : ℕ, 0 < t ∧ (t:ℝ)^2 ≤ q ∧ (t:ℝ) ≤ K ∧
      (q < 4*(t:ℝ)^2 ∨ K < 2*(t:ℝ)) := by
  have ex : ∃ m : ℕ, q < (m:ℝ)^2 ∨ K < (m:ℝ) := by
    obtain ⟨m,h⟩ := exists_nat_gt K
    exact ⟨m,Or.inr h⟩
  let m := Nat.find ex
  have h : q < (m:ℝ)^2 ∨ K < (m:ℝ) := Nat.find_spec ex
  have large : 1 < m := by
    by_contra! no
    have u : (m:ℝ) ≤ 1 := by exact_mod_cast no
    rcases h with a | a
    · nlinarith [Nat.cast_nonneg (α:=ℝ) m]
    linarith
  let t := m-1
  have lt : t < m := by unfold t; omega
  have upper := Nat.find_min ex lt
  push Not at upper
  have le : (m:ℝ) ≤ 2*(t:ℝ) := by exact_mod_cast (by unfold t; omega : m ≤ 2*t)
  refine ⟨t,by unfold t; omega,upper.1,upper.2,?_⟩
  rcases h with a|a
  · exact Or.inl (by nlinarith [Nat.cast_nonneg (α:=ℝ) m])
  exact Or.inr (by linarith)

theorem select_ratio (ht : 0 < t) (tq : (t:ℝ)^2 ≤ q) (tk : (t:ℝ) ≤ K) :
    ∃ g : ℕ, 2 ≤ g ∧ q*K ≤ (g:ℝ)^2*(t:ℝ)^3 ∧ (g:ℝ)^2*(t:ℝ)^3 ≤ 4*(q*K) := by
  have a : (1:ℝ) ≤ t := by exact_mod_cast ht
  have b : (1:ℝ) ≤ (t:ℝ)^3 := one_le_pow₀ a
  have ex : ∃ i : ℕ, 2 ≤ i ∧ q*K ≤ (i:ℝ)^2*(t:ℝ)^3 := by
    obtain ⟨j,h⟩ := exists_nat_gt (q*K)
    refine ⟨j+2,by omega,?_⟩
    have le : (j:ℝ) ≤ ((j+2:ℕ):ℝ)^2 := by push_cast; nlinarith
    exact (h.le.trans le).trans (le_mul_of_one_le_right (sq_nonneg _) b)
  let g := Nat.find ex
  obtain ⟨pg,small⟩ : 2 ≤ g ∧ q*K ≤ (g:ℝ)^2*(t:ℝ)^3 := Nat.find_spec ex
  refine ⟨g,pg,small,?_⟩
  by_cases eq : g = 2
  · rw [eq]
    push_cast
    have := mul_le_mul tq tk (by positivity) ((sq_nonneg _).trans tq)
    linarith
  have less := Nat.find_min ex (by omega : g-1 < g)
  have prev : ((g-1:ℕ):ℝ)^2*(t:ℝ)^3 < q*K := lt_of_not_ge (fun h => less ⟨by omega,h⟩)
  have l : (g:ℝ) ≤ 2*((g-1:ℕ):ℝ) := by exact_mod_cast (by omega : g ≤ 2*(g-1))
  have l' : (g:ℝ)^2 ≤ 4*((g-1:ℕ):ℝ)^2 := by nlinarith [Nat.cast_nonneg (α:=ℝ) g]
  linarith [mul_le_mul_of_nonneg_right l' (by positivity : 0 ≤ (t:ℝ)^3)]


/-- The family will use at most a constant times t ranges of ratio g. -/
def Profile (n : ℕ) (q K : ℝ) (t g : ℕ) : Prop :=
  0 < t ∧ 2 ≤ g ∧ n ≤ g^(32768*t) ∧ (t:ℝ)^2 ≤ q ∧ (t:ℝ) ≤ K ∧
    ((g:ℝ)^2*t ≤ 16*K ∨ (g:ℝ)^2*t^2 ≤ 8*q)

def Necessary (n : ℕ) (q K : ℝ) : Prop :=
  ∀ b r : ℕ, 0 < b → 0 < r → 2^(8*(b*r)) ≤ n →
    2^20*q*K ≤ (2:ℝ)^b*r^2*(b*r) → (r:ℝ)^2 < 64*q ∧ (r:ℝ) < 512*K

theorem dimensions {n : ℕ} (ok : Necessary n q K) (ht : 0 < t) (hg : 2 ≤ g)
    (small : q < 4*(t:ℝ)^2 ∨ K < 2*(t:ℝ)) (le : q*K ≤ (g:ℝ)^2*(t:ℝ)^3) :
    n ≤ g^(32768*t) := by
  let a := Nat.clog 2 g
  have pa : 0 < a := Nat.clog_pos (by decide) hg
  have low : g ≤ 2^a := Nat.le_pow_clog (by decide) g
  have high : 2^a ≤ g^2 := by
    have h : 2^a.pred < g := Nat.pow_pred_clog_lt_self 2 hg
    rw [← Nat.succ_pred_eq_of_pos pa,pow_succ,sq]
    exact Nat.mul_le_mul h.le hg
  have ge : (g:ℝ)^2 ≤ 2^(2*a) := by
    have h : (g:ℝ) ≤ 2^a := by exact_mod_cast low
    rw [mul_comm 2 a,pow_mul]
    gcongr
  have prod : 2^20*q*K ≤ (2:ℝ)^(2*a)*((1024*t:ℕ):ℝ)^2*
      (((2*a:ℕ):ℝ)*((1024*t:ℕ):ℝ)) := by
    have aa : (1:ℝ) ≤ a := by exact_mod_cast pa
    have h := mul_le_mul_of_nonneg_right ge (by positivity : (0:ℝ) ≤ t^3)
    have h' := mul_le_mul_of_nonneg_right aa (by positivity : (0:ℝ) ≤ 2^(2*a)*(t:ℝ)^3)
    push_cast
    linarith only [le,h,h',show 0 ≤ (2:ℝ)^(2*a)*(t:ℝ)^3 by positivity]
  have lt : n < 2^(8*(2*a*(1024*t))) := by
    by_contra! large
    obtain ⟨i,j⟩ := ok (2*a) (1024*t) (by omega) (by omega) large prod
    push_cast at i j
    rcases small with x|x
    · nlinarith
    linarith
  refine lt.le.trans ?_
  rw [show 8*(2*a*(1024*t)) = a*(16384*t) by ring,pow_mul,
    show 32768*t = 2*(16384*t) by ring,pow_mul g]
  exact Nat.pow_le_pow_left high _

theorem profile_of_range {n : ℕ} (ht : 0 < t) (hg : 2 ≤ g)
    (tq : (t:ℝ)^2 ≤ q) (tk : (t:ℝ) ≤ K)
    (either : q < 4*(t:ℝ)^2 ∨ K < 2*(t:ℝ))
    (hi : (g:ℝ)^2*(t:ℝ)^3 ≤ 4*(q*K)) (size : n ≤ g^(32768*t)) :
    Profile n q K t g := by
  have pn : (0:ℝ) < t := by exact_mod_cast ht
  refine ⟨ht,hg,size,tq,tk,?_⟩
  rcases either with h|h
  · left
    apply le_of_mul_le_mul_right _ (by positivity : (0:ℝ) < (t:ℝ)^2)
    linarith only [hi,mul_le_mul_of_nonneg_right h.le (by linarith : 0 ≤ K)]
  right
  apply le_of_mul_le_mul_right _ pn
  linarith only [hi,mul_le_mul_of_nonneg_left h.le ((sq_nonneg _).trans tq)]

theorem profile_exists {n : ℕ} (hq : 1 ≤ q) (hk : 1 ≤ K) (ok : Necessary n q K) :
    ∃ t g, Profile n q K t g := by
  obtain ⟨t,ht,tq,tk,either⟩ := select_height hq hk
  obtain ⟨g,hg,lo,hi⟩ := select_ratio ht tq tk
  exact ⟨t,g,profile_of_range ht hg tq tk either hi (dimensions ok ht hg either lo)⟩

end Knowing.Encoder
