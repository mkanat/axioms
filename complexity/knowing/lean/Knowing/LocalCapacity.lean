import Knowing.LocalAdvantage
import Knowing.OracleTable

/-! # Fitting the width and fan-in parameters into one elementary inequality -/

noncomputable section
namespace Knowing.Packing.Local
open Knowing.Packing.Smaller
open Finset
open scoped Classical

open Cslib.Circuits.Monotone.RealWPluck

variable {l k t Q v : ℕ}

def Capacity (l k t : ℕ) := 8192*t*(l+k) ≤ l^2
def ratio (l t : ℕ) := l / (1024*t)

theorem Capacity.width (h : Capacity l k t) (pos : 0 < l) : 8192*t ≤ l := by
  unfold Capacity at h
  rw [sq,mul_add] at h
  exact Nat.le_of_mul_le_mul_right ((Nat.le_add_right _ _).trans h) pos

theorem Capacity.gates (h : Capacity l k t) (pos : 0 < t) : k ≤ l^2 := by
  exact (Nat.le_add_left k l).trans ((Nat.le_mul_of_pos_left _ (by positivity)).trans
    (show 8192*t*(l+k) ≤ l^2 from h))

theorem Capacity.ratio (h : Capacity l k t) (pos : 0 < l) (tp : 0 < t) :
    8 ≤ Local.ratio l t ∧ 2*k ≤ Local.ratio l t * l := by
  have le := h.width pos
  have p : 0 < 1024*t := by positivity
  unfold Local.ratio
  have c := Nat.lt_mul_div_succ l p
  constructor
  · rw [Nat.le_div_iff_mul_le p]
    omega
  have low : l ≤ 2*(1024*t)*(l/(1024*t)) := by
    rw [mul_add,mul_one] at c
    rw [mul_assoc]
    omega
  apply Nat.le_of_mul_le_mul_left _ (by positivity : 0 < 2*(1024*t))
  have top := Nat.mul_le_mul_right l low
  unfold Capacity at h
  linarith only [top,h,Nat.zero_le (t*l),Nat.zero_le (t*k)]

theorem ratio_scale (l v t : ℕ) :
    2*(ratio l t * (1024*v*t)) ≤ 2*l*v := by
  have h := Nat.mul_le_mul_right v (Nat.mul_div_le l (1024*t))
  unfold ratio
  linarith only [h]

theorem table_params (big : 10 ≤ l) :
    1 ≤ hrBits 2 l ∧ 2*l*hrBits 2 l ≤ hrQ 2 l ∧
    2*l+1 ≤ hrQ 2 l ∧ Fintype.card (Cells l) ≤ (hrQ 2 l)^2 := by
  have h := hrCol_lt_hrQ (by decide : 2 ≤ 2) (show max 10 2 ≤ l from big)
  have bits : 0 < hrBits 2 l := by unfold hrBits; omega
  have a : 2*l ≤ hrCol 2 l := Nat.le_mul_of_pos_right _ bits
  refine ⟨bits,h.le,by omega,?_⟩
  rw [Fintype.card_prod,Fintype.card_fin,Fintype.card_fin,sq]
  exact Nat.mul_le_mul_right _ h.le

def precision (v t : ℕ) := 16*v*t

theorem local_spread (vpos : 1 ≤ v) (tp : 1 ≤ t) (le : 2*l+1 ≤ 2^v) :
    6*(Nat.log 2 (2^precision v t * (l+l+1))+1)*8 ≤ 1024*v*t := by
  have h := Nat.log_mono_right (b:=2) (Nat.mul_le_mul_left (2^precision v t) le)
  rw [← pow_add,Nat.log_pow (by decide)] at h
  rw [two_mul] at h
  unfold precision at *
  linarith only [h,Nat.le_mul_of_pos_right v tp,vpos]

end Knowing.Packing.Local
