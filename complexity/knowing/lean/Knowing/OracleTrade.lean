import Knowing.SmallerCliques

/-! # Eliminating the oracle-size exponent from the lower bound -/

noncomputable section
namespace Knowing.Packing.Smaller
open Finset
open scoped Classical

variable {x j a m b n k N s : ℕ} {p q : ℝ}

def charge (n s : ℕ) := n^2 * digits s + (digits s)^3

theorem initial_range (six : 6 ≤ m) : 32*m+1 ≤ 8*m^2 := by
  nlinarith

theorem edge_cost (start : 6 ≤ m) (high : 2^20 ≤ x)
    (lo : 32*m ≤ b) (hi : b ≤ 8*m^2)
    (width : x^(24*m^2-(b+1)) ≤ n) (cost : x^(2*b-64*m) ≤ digits s) :
    x^(48*m^2-192*m) ≤ charge n s := by
  have pos : 0 < x := by omega
  apply le_trans _ (Nat.le_add_right (n^2 * digits s) _)
  apply le_trans _ (Nat.mul_le_mul (Nat.pow_le_pow_left width 2) cost)
  rw [← pow_mul,← pow_add]
  exact Nat.pow_le_pow_right pos (by omega)

theorem log_size {w : ℕ} (le : 2^w < s) : w ≤ digits s := by
  have h := Nat.log_mono_right (b:=2) le.le
  rw [Nat.log_pow (by decide)] at h
  unfold digits
  omega

theorem combination (start : 6 ≤ m) (g : Window x j (16*m^2))
    (enough : x^(24*m^2+4) ≤ N) (gap : 1/4 < p-q)
    (solve : solvesWith N ((N+1)/2) n s p q) :
    x^(48*m^2-192*m) ≤ charge n s := by
  let S := (range (8*m^2+1)).filter fun b => 32*m+1 ≤ b ∧ n ≤ x^(24*m^2-b)
  by_cases wide : x^(24*m^2-(32*m+1)) ≤ n
  · have high := g.high
    exact edge_cost (b:=32*m) start high (by omega) (by have := initial_range start; omega)
      wide (by rw [show 2*(32*m)-64*m=0 by omega,pow_zero]; have := digits_pos s; omega)
  have mem : 32*m+1 ∈ S := mem_filter.mpr ⟨mem_range_succ_iff.mpr (initial_range start),
    le_rfl,(lt_of_not_ge wide).le⟩
  obtain ⟨b,hb,last⟩ := S.exists_max_image id ⟨_,mem⟩
  obtain ⟨range,lo,fit⟩ := mem_filter.mp hb
  have hi := mem_range_succ_iff.mp range
  have cost := log_size (smaller_half start lo hi g fit enough gap solve)
  by_cases endpt : b = 8*m^2
  · apply le_trans _ (Nat.le_add_left ((digits s)^3) _)
    apply le_trans _ (Nat.pow_le_pow_left cost 3)
    rw [← pow_mul]
    exact Nat.pow_le_pow_right g.pos (by omega)
  apply edge_cost start g.high (by omega : 32*m ≤ b) hi _ cost
  by_contra! h
  have hm : b+1 ∈ S := mem_filter.mpr ⟨mem_range_succ_iff.mpr (by omega),by omega,h.le⟩
  exact (Nat.lt_succ_self b).not_ge (last _ hm)

theorem uniform_band (start : 6 ≤ m) (g : Window x j (16*m^2))
    (enough : x^(24*m^2+4) ≤ N) (top : N ≤ x^(24*(m+1)^2+4))
    (gap : 1/4 < p-q) (solve : solvesWith N ((N+1)/2) n s p q) :
    N^2 ≤ x^(300*m) * charge n s := by
  apply (Nat.pow_le_pow_left top _).trans
  apply le_trans _ (Nat.mul_le_mul_left _ (combination start g enough gap solve))
  rw [← pow_mul,← pow_add,show (m+1)^2=m^2+2*m+1 by ring]
  exact Nat.pow_le_pow_right g.pos (by omega)

end Knowing.Packing.Smaller
