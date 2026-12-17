import Knowing.LevelHeights

/-! # Balancing a pair of binomial coefficients to bound small levels -/

noncomputable section
namespace Knowing.Capacity
open Finset
open scoped Classical

variable {q i j a b d k : ℕ}

theorem closer (q : ℕ) (le : i ≤ j) :
    q.choose i * q.choose (j+1) ≤ q.choose (i+1) * q.choose j := by
  have m := Nat.add_one_mul_choose_eq q i
  have h := Nat.add_one_mul_choose_eq q j
  rw [Nat.choose_succ_succ'] at m h
  have e : q.choose i * (q.choose j + q.choose (j+1)) ≤
      (q.choose i + q.choose (i+1)) * q.choose j := by
    apply Nat.le_of_mul_le_mul_right _ (show 0 < i+1 by omega)
    calc
      _ ≤ q.choose i * (q.choose j + q.choose (j+1)) * (j+1) := by gcongr
      _ = (q.choose i + q.choose (i+1)) * q.choose j * (i+1) := by
        rw [mul_assoc,← h,mul_right_comm (q.choose i+_),← m]; ring
  rwa [mul_add,add_mul (q.choose i),add_le_add_iff_left] at e

theorem inward (q i j d : ℕ) :
    q.choose i * q.choose (i+j+d) ≤ q.choose (i+j) * q.choose (i+d) := by
  induction j generalizing i d with
  | zero => simp
  | succ j ih =>
    cases d with
    | zero => simp [mul_comm]
    | succ d =>
      rw [show i+(j+1)+(d+1) = ((i+1)+j+d)+1 by omega]
      apply (closer q (show i ≤ i+1+j+d by omega)).trans
      simpa only [show i+(j+1) = i+1+j by omega,show i+(d+1) = i+1+d by omega]
        using ih (i+1) d

theorem trade (q : ℕ) (cap : b ≤ k) (mid : a+d ≤ b) :
    multiplicity q k a * multiplicity q k b ≤
      multiplicity q k (a+d) * multiplicity q k (b-d) := by
  let i := k-b
  let j := b-a-d
  have f := inward q i j d
  rw [show i+j+d = k-a by unfold i j; omega,show i+j = k-(a+d) by unfold i j; omega,
    show i+d = k-(b-d) by unfold i; omega] at f
  exact (mul_comm ..).le.trans f

theorem moves (a : ℕ) (cap : b ≤ k) :
    b+1 ≤ a + ((range (k+1)).filter (fun d => a+d ≤ b)).card := by
  by_cases lt : b < a
  · omega
  have s : range (b-a+1) ⊆ (range (k+1)).filter fun d => a+d ≤ b := by
    intro d hd
    simp at hd ⊢
    omega
  have h := card_le_card s
  rw [card_range] at h
  omega

theorem swap_pairs (q k a : ℕ) :
    let R := range (k+1)
    let P := multiplicity q k
    (∑ b ∈ R, ∑ _ ∈ R.filter (fun d => a+d ≤ b), P a * P b) ≤ layer q k ^ 2 := by
  intro R P
  let U := (R ×ˢ R).filter fun z => a+z.2 ≤ z.1
  let f := fun z : ℕ × ℕ => (a+z.2,z.1-z.2)
  have le {e} (h : e ∈ U) : e.1 ≤ k ∧ a+e.2 ≤ e.1 := by
    simp [U,R] at h
    omega
  have maps : Set.MapsTo f ↑U ↑(R ×ˢ R) := by
    intro x hx
    have := le hx
    simp [R,f]
    omega
  have inj : Set.InjOn f ↑U := by
    intro x hx y hy e
    have tx := le hx
    have ty := le hy
    simp [f] at e
    ext <;> omega
  calc
    _ = ∑ z ∈ U, P a * P z.1 := by
      simp only [U,sum_filter,sum_product]
    _ ≤ ∑ z ∈ U, P (f z).1 * P (f z).2 :=
      sum_le_sum fun _ h => trade _ (le h).1 (le h).2
    _ = ∑ z ∈ U.image f, P z.1 * P z.2 := by rw [sum_image inj]
    _ ≤ ∑ z ∈ R ×ˢ R, P z.1 * P z.2 :=
      sum_le_sum_of_subset (image_subset_iff.mpr maps)
    _ = _ := by
      rw [sum_product]
      simp only [← mul_sum,← sum_mul,R,P,total,sq]

theorem one_level (q k a : ℕ) :
    multiplicity q k a * moment q k ≤ (a+1) * layer q k ^ 2 := by
  let P := multiplicity q k
  let R := range (k+1)
  have sub : P a ≤ layer q k := by
    by_cases h : a ≤ k
    · rw [← total]
      exact single_le_sum (fun _ _ => Nat.zero_le _) (mem_range.mpr (Nat.lt_succ_of_le h))
    have cap := positive_layer q k
    simp [P,multiplicity,show k-a=0 by omega]
    exact cap
  rw [moment,mul_sum]
  calc
    _ ≤ ∑ b ∈ R, (P a * a * P b +
        ∑ _ ∈ R.filter (fun d => a+d ≤ b), P a * P b) := by
      apply sum_le_sum
      intro b hb
      rw [sum_const,smul_eq_mul,← mul_assoc]
      have m := moves a (Nat.le_of_lt_succ (mem_range.mp hb))
      exact (Nat.mul_le_mul_left (P a*P b) m).trans_eq (by ring)
    _ ≤ P a*a*layer q k + layer q k ^ 2 := by
      rw [sum_add_distrib,← mul_sum,show ∑ i ∈ R, P i = layer q k from total ..]
      exact Nat.add_le_add_left (swap_pairs q k a) _
    _ ≤ layer q k*a*layer q k + layer q k ^ 2 := by gcongr
    _ = _ := by ring

end Knowing.Capacity
