import Mathlib.Analysis.InnerProductSpace.Basic
import Mathlib.Tactic.Linarith
import Mathlib.Tactic.Ring

/-! Suppose sending and receiving use copies of one comparison.
The response to a mismatch of x gaps is the inner product g x.
Assume no common part a gap apart and
normalization across the two neighboring steps. No regularity,
dyadic refinement or continuum motion is assumed. -/
noncomputable section
open scoped InnerProductSpace
open Finset
set_option autoImplicit false
namespace Arrival

variable {E : Type*} [NormedAddCommGroup E] [InnerProductSpace ℝ E]
local notation "ip" => inner ℝ

structure Gate (E : Type*) [NormedAddCommGroup E] [InnerProductSpace ℝ E] where
  v : ℝ → E
  g : ℝ → ℝ
  meet : ∀ x y, ip (v x) (v y) = g (x-y)
  far : ∀ x, 1 ≤ x → g x=0
  total : ∀ x, 0 ≤ x → x ≤ 1 → g x+g (1-x)=1

namespace Gate
variable (G : Gate E)

lemma reflect (x : ℝ) : G.g (-x) = G.g x := by
  have h := real_inner_comm (G.v x) (G.v 0)
  rw [G.meet, G.meet, sub_zero, zero_sub] at h
  exact h

/-- The share passed to the next step. -/
def p (x : ℝ) := 1-G.g x
/-- Sum of the shares beginning with the first step. -/
def C (x : ℝ) := if x<0 then G.g x else 1

lemma p_zero : G.p 0=0 := by
  have h := G.total 0 le_rfl (by norm_num)
  rw [sub_zero, G.far 1 le_rfl] at h
  unfold p
  linarith

lemma p_one : G.p 1=1 := by simp [p,G.far 1 le_rfl]

lemma small (x : ℝ) : G.g x ≤ 1 := by
  have h := real_inner_self_nonneg (x:=G.v x - G.v 0)
  rw [inner_sub_left,inner_sub_right,inner_sub_right,G.meet,G.meet,G.meet,G.meet,
    sub_self, sub_self, sub_zero, zero_sub, G.reflect] at h
  have h0 := G.p_zero
  unfold p at h0
  linarith

lemma complement (a : ℝ) (ha : 0≤a) (ha' : a≤1) : G.p (1-a)=1-G.p a := by
  unfold p
  linarith [G.total a ha ha']

lemma low (x : ℝ) (hx : x≤ -1) : G.C x=0 := by
  unfold C
  rw [ite_eq_left (by linarith : x<0), ← G.reflect, G.far _ (by linarith)]

lemma high (x : ℝ) (hx : 0≤x) : G.C x=1 := by
  exact ite_eq_right (not_lt.mpr hx)

lemma step (x : ℝ) : G.g x = G.C x-G.C (x-1) := by
  rcases lt_or_ge x 0 with h|h
  · rw [G.low (x-1) (by linarith)]
    simp [C,h]
  rw [G.high _ h]
  rcases lt_or_ge x 1 with h'|h'
  · unfold C
    rw [ite_eq_left (by linarith : x-1<0),← G.reflect (x-1),neg_sub]
    linarith [G.total x h h'.le]
  rw [G.high _ (by linarith),G.far _ h',sub_self]

def block (N : ℕ) (a : ℝ) := ∑ j ∈ range N, G.v (a+j)

lemma strip (N : ℕ) (a b : ℝ) :
    ip (G.v a) (G.block N b)=G.C (a-b)-G.C (a-b-N) := by
  unfold block
  induction N with
  | zero => simp
  | succ N ih =>
    rw [sum_range_succ,inner_add_right,ih,G.meet,G.step,Nat.cast_succ]
    rw [show a-(b+N)=a-b-N by ring,show a-b-((N:ℝ)+1)=a-b-N-1 by ring]
    ring

lemma count (N k : ℕ) (s : ℝ) (h : k<N) (hs : 0≤s) (ht : s≤1) :
    ∑ j ∈ range N, G.C (j-(k+s)) = (N:ℝ)-k-G.p s := by
  change k+1 ≤ N at h
  induction N, h using Nat.le_induction with
  | base =>
    have hz : ∑ j ∈ range k, G.C (j-(k+s))=0 := by
      apply sum_eq_zero
      intro j hj
      have : (j:ℝ)+1 ≤ k := by exact_mod_cast mem_range.mp hj
      apply G.low
      linarith
    have hc : G.C (-s)=1-G.p s := by
      rcases hs.eq_or_lt with h|h
      · subst s
        simp [G.p_zero,G.high 0 le_rfl]
      simp [C,h,G.reflect,p]
    rw [sum_range_succ,hz,Nat.cast_succ,show (k:ℝ)-(k+s)= -s by ring,hc]
    ring
  | succ m hm ih =>
    have : (k:ℝ)+1 ≤ m := by exact_mod_cast hm
    rw [sum_range_succ,ih,Nat.cast_succ,G.high (m-(k+s)) (by linarith)]
    ring

/-- Compare two equal rows started k+s apart. -/
lemma blocks (N k : ℕ) (a b s : ℝ) (h : k<N) (hs : 0≤s) (ht : s≤1)
    (hab : b-a=k+s) :
    ip (G.block N a) (G.block N b) = (N:ℝ)-k-G.p s := by
  rw [block,sum_inner,← G.count N k s h hs ht]
  apply sum_congr rfl
  intro j hj
  have : (j:ℝ)+1≤N := by exact_mod_cast mem_range.mp hj
  have : 0≤(k:ℝ) := Nat.cast_nonneg k
  rw [G.strip,G.low (a+j-b-N) (by linarith),sub_zero]
  congr 1
  linarith

def changeRow (N : ℕ) (x s : ℝ) := G.block N (x+s)-G.block N x

lemma size (N : ℕ) (x s : ℝ) (h : 0<N) (hs : 0≤s) (ht : s≤1) :
    ip (G.changeRow N x s) (G.changeRow N x s)=2*G.p s := by
  have h0 : ∀ y, ip (G.block N y) (G.block N y)=(N:ℝ) := by
    intro y
    rw [G.blocks N 0 y y 0 h le_rfl (by norm_num) (by simp),G.p_zero]
    simp
  unfold changeRow
  rw [inner_sub_left,inner_sub_right,inner_sub_right,h0,h0,
    real_inner_comm (G.block N x) (G.block N (x+s)),
    G.blocks N 0 x (x+s) s h hs ht (by simp)]
  simp
  ring

/-- Compare a shift of one row with a shift of another. -/
lemma cross (N k : ℕ) (x y a b : ℝ) (h : k+1<N)
    (hxy : y-x=k+1) (ha : 0≤a) (hab : a≤b) (hb : b≤1) :
    ip (G.changeRow N x a) (G.changeRow N y b)=G.p b-G.p a-G.p (b-a) := by
  have h' : k<N := by omega
  have h1 : a≤1 := by linarith
  have h2 : 0≤b := by linarith
  unfold changeRow
  rw [inner_sub_left, inner_sub_right, inner_sub_right,
    G.blocks N (k+1) (x+a) (y+b) (b-a) h (by linarith) (by linarith)
      (by rw [Nat.cast_succ]; linarith),
    G.blocks N k (x+a) y (1-a) h' (by linarith) (by linarith) (by linarith),
    G.blocks N (k+1) x (y+b) b h h2 hb (by rw [Nat.cast_succ]; linarith),
    G.blocks N (k+1) x y 0 h le_rfl (by norm_num) (by rw [Nat.cast_succ]; linarith),
    G.complement a ha h1, G.p_zero, Nat.cast_succ]
  ring

/-- Repeating the comparison on n+1 slots. -/
lemma finite (n : ℕ) (a b : ℝ) (ha : 0≤a) (hab : a≤b) (hb : b≤1) :
    (n:ℝ)*(G.p b-G.p a-G.p (b-a))^2 ≤ 4*G.p a*G.p b := by
  let u := G.changeRow (n+1) 0 a
  let v := fun j : ℕ => G.changeRow (n+1) (j+1) b
  let z := ∑ j ∈ range n, v j
  have huu : ip u u=2*G.p a := G.size _ _ _ (by omega) ha (by linarith)
  have huv : ip u z=(n:ℝ)*(G.p b-G.p a-G.p (b-a)) := by
    unfold z
    rw [inner_sum]
    have h : ∀ j ∈ range n, ip u (v j)=G.p b-G.p a-G.p (b-a) := by
      intro j hj
      have := mem_range.mp hj
      exact G.cross _ j _ _ _ _ (by omega) (by ring) ha hab hb
    rw [sum_congr rfl h]
    simp
    ring
  have off (i j : ℕ) (h : i<j) (hj : j<n) : ip (v i) (v j)=0 := by
    obtain ⟨k,hk⟩ := Nat.exists_eq_add_of_le (show i+1≤j from h)
    have hc : (j:ℝ)=i+1+k := by exact_mod_cast hk
    unfold v
    rw [G.cross _ k _ _ b b (by omega) (by linarith) (by linarith) le_rfl hb,
      sub_self,sub_self,G.p_zero,sub_zero]
  have hvv : ip z z=(n:ℝ)*(2*G.p b) := by
    unfold z
    rw [sum_inner]
    have h : ∀ i ∈ range n, ip (v i) (∑ j ∈ range n, v j)=2*G.p b := by
      intro i hi
      rw [inner_sum,sum_eq_single_of_mem i hi]
      · exact G.size _ _ _ (by omega) (by linarith) hb
      intro j hj hji
      rcases lt_or_gt_of_ne hji with h'|h'
      · rw [real_inner_comm]
        exact off j i h' (mem_range.mp hi)
      exact off i j h' (mem_range.mp hj)
    rw [sum_congr rfl h]
    simp
  have cs := real_inner_mul_inner_self_le u z
  rw [huu,huv,hvv] at cs
  rcases eq_zero_or_pos n with h|h
  · have hu := real_inner_self_nonneg (x:=u)
    have hv := real_inner_self_nonneg (x:=v 0)
    rw [huu] at hu
    rw [show ip (v 0) (v 0)=2*G.p b from G.size _ _ _ (by omega) (by linarith) hb] at hv
    rw [h,Nat.cast_zero,zero_mul]
    nlinarith [mul_nonneg hu hv]
  apply le_of_mul_le_mul_left _ (show (0:ℝ)<n by exact_mod_cast h)
  linarith

lemma add (a b : ℝ) (ha : 0≤a) (hab : a≤b) (hb : b≤1) :
    G.p b=G.p a+G.p (b-a) := by
  by_contra H
  have ne : G.p b-G.p a-G.p (b-a) ≠ 0 := by intro h; exact H (by linarith)
  obtain ⟨n,hn⟩ := exists_nat_gt (4*G.p a*G.p b/(G.p b-G.p a-G.p (b-a))^2)
  exact (not_lt.mpr (G.finite n a b ha hab hb)) ((div_lt_iff₀ (sq_pos_of_ne_zero ne)).mp hn)

lemma twice (a : ℝ) (ha : 0≤a) (ha' : a≤1) :
    ∃ u : ℝ, 0≤u ∧ u≤1 ∧ G.p u-u = 2*(G.p a-a) := by
  by_cases h : 2*a≤1
  · refine ⟨2*a,by linarith,h,?_⟩
    have he := G.add a (2*a) ha (by linarith) h
    rw [show 2*a-a=a by ring] at he
    linarith
  refine ⟨2*a-1,by linarith,by linarith,?_⟩
  have he := G.add (2*a-1) a (by linarith) (by linarith) ha'
  rw [show a-(2*a-1)=1-a by ring,G.complement a ha ha'] at he
  linarith

lemma upper (a : ℝ) (ha : 0≤a) (ha' : a≤1) : G.p a ≤ a := by
  by_contra! H
  have h (n : ℕ) : ∃ u : ℝ, 0≤u ∧ u≤1 ∧ (n+1)*(G.p a-a)≤ G.p u-u := by
    induction n with
    | zero => exact ⟨a,ha,ha',by simp⟩
    | succ n ih =>
      obtain ⟨x,hx,hx',hd⟩ := ih
      obtain ⟨u,hu,hu',he⟩ := G.twice x hx hx'
      refine ⟨u,hu,hu',?_⟩
      rw [Nat.cast_succ,he]
      nlinarith [mul_nonneg (Nat.cast_nonneg (α:=ℝ) n) (sub_nonneg.mpr H.le)]
  obtain ⟨n,hn⟩ := exists_nat_gt (1/(G.p a-a))
  obtain ⟨u,hu,hu₁,hd⟩ := h n
  have he := (div_lt_iff₀ (sub_pos.mpr H)).mp hn
  have hm : G.p u≤1 := by unfold p; linarith [G.total u hu hu₁,G.small (1-u)]
  linarith

/-- The part remaining in the first step is exactly one minus the offset. -/
theorem share (a : ℝ) (ha : 0≤a) (ha' : a≤1) : G.g a=1-a := by
  have h := G.upper a ha ha'
  have h' := G.upper (1-a) (by linarith) (by linarith)
  rw [G.complement a ha ha'] at h'
  unfold p at *
  linarith

/-- Squaring and renormalizing the two shares would give 1/10 at a quarter
gap and 1/2 at half a gap. Rows of length four already rule it out. -/
theorem squareFails (ha : G.p (1/4)=1/10) (hb : G.p (1/2)=1/2) : False := by
  have h := G.finite 3 (1/4) (1/2) (by norm_num) (by norm_num) (by norm_num)
  rw [show (1:ℝ)/2-1/4=1/4 by norm_num,ha,hb] at h
  norm_num at h

end Gate
end Arrival
