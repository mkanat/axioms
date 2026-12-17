import Knowing.CellCount
import Mathlib.Data.Nat.Choose.Vandermonde

/-! # The weighted cost of omitted colors -/

noncomputable section
namespace Knowing.GraphCode
open Finset
open scoped Classical

namespace Palette

/-- The weighted number of words of length n with an alphabet of size q.
Each omitted letter allows any subset of three independent markers. -/
def charge (q n : ℕ) := ∑ j ∈ range (q+1), q.choose j * 7^j * (q-j)^n

theorem convolution (a b : ℕ) (f : ℕ → ℕ) :
    (∑ r ∈ range (a+b+1), (a+b).choose r * f r) =
      ∑ i ∈ range (a+1), ∑ j ∈ range (b+1), a.choose i * b.choose j * f (i+j) := by
  let S := range (a+1) ×ˢ range (b+1)
  let g := fun x : ℕ × ℕ => x.1+x.2
  let w := fun x : ℕ × ℕ => a.choose x.1 * b.choose x.2 * f (g x)
  have maps : ∀ x ∈ S, g x ∈ range (a+b+1) := by
    simp [S,g]
    omega
  rw [← sum_product']
  change _ = ∑ x ∈ S, w x
  rw [← sum_fiberwise_of_maps_to maps w]
  refine sum_congr rfl fun r _ => ?_
  rw [Nat.add_choose_eq,sum_mul]
  have sub : S.filter (fun x => g x = r) ⊆ Finset.antidiagonal r :=
    fun _ h => Finset.mem_antidiagonal.mpr (mem_filter.mp h).2
  rw [← sum_subset sub]
  · exact sum_congr rfl fun x hx => by simp [w,(mem_filter.mp hx).2]
  intro x hx out
  have bad : x.1 > a ∨ x.2 > b := by
    have eq : g x = r := Finset.mem_antidiagonal.mp hx
    simp [S,eq] at out
    omega
  rcases bad with h|h <;> simp [Nat.choose_eq_zero_of_lt h]

theorem split (a b m : ℕ) :
    charge (a+b) m =
      ∑ z ∈ range (m+1), m.choose z * charge a z * charge b (m-z) := by
  unfold charge
  rw [show (∑ j ∈ range (a+b+1), (a+b).choose j * 7^j * (a+b-j)^m) =
      ∑ j ∈ range (a+b+1), (a+b).choose j * (7^j * (a+b-j)^m) by simp_rw [mul_assoc]]
  rw [convolution a b (fun k => 7^k * (a+b-k)^m)]
  simp_rw [mul_sum,sum_mul]
  conv_rhs =>
    rw [sum_comm]
    arg 2
    ext
    rw [sum_comm]
  conv_rhs => rw [sum_comm]
  apply sum_congr rfl
  intro i hi
  apply sum_congr rfl
  intro j hj
  simp only [mem_range] at hi hj
  rw [show a+b-(i+j) = (a-i)+(b-j) by omega,pow_add,add_pow]
  simp_rw [mul_sum]
  exact sum_congr rfl fun _ _ => by simp only [Nat.cast_id]; ring

theorem unused (q : ℕ) : charge q 0 = 8^q := by
  rw [show 8^q = (7+1)^q from rfl,add_pow]
  unfold charge
  apply sum_congr rfl
  intro i _
  simp [mul_comm]

theorem letters (q m : ℕ) : q^m ≤ charge q m := by
  have h := single_le_sum (f:=fun j => q.choose j * 7^j * (q-j)^m)
    (fun _ _ => Nat.zero_le _) (show 0 ∈ range (q+1) by simp)
  simpa [charge] using h

theorem disabled (q m : ℕ) : 8^q * 0^m ≤ charge q m := by
  cases m <;> simp [unused]

end Palette

end Knowing.GraphCode
