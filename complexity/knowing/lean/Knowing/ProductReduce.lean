import Knowing.ProductPairs

/-! # From windows of correct products to a sparse shift with unrestricted errors -/

noncomputable section
namespace Knowing.Routing
open Finset
open scoped Classical

variable {n m j D t h M T F P U Q : ℕ}
    {Y : Outputs} {x : Fin (2^m) → ℕ}

/-- U is the place value of the lowest free bit of the first operand. -/
def rectangle (m U a : ℕ) (i : Fin (2^m)) := a + U*i.val

theorem window_density {a : ℕ} (S : Finset (Fin (2^m))) (pos : 0 < U)
    (which : 2^j = U ∨ 2^j = U*M) (pM : 0 < M) (width : M = h*T) (size : T = 2^D*F)
    (small : t < T) (large : F ≤ t) (no : ¬ 2^D ∣ t) :
    S.card ≤ (S.image (fun i => window j m (t*rectangle m U a i))).card * (h*2^D) := by
  have hpos : 0 < h := Nat.pos_of_ne_zero fun e => by rw [e,zero_mul] at width; omega
  rcases which with low|high
  · have same (i : Fin (2^m)) : window j m (t*rectangle m U a i) =
        (t*a/U+t*i.val)%2^m := by
      unfold window rectangle
      rw [low,Nat.mul_add,mul_left_comm t U,Nat.add_mul_div_left _ _ pos]
    simp_rw [same]
    exact (low_fibers _ S no).trans
      (Nat.mul_le_mul_left _ (Nat.le_mul_of_pos_left _ hpos))
  · have same (i : Fin (2^m)) : window j m (t*rectangle m U a i) =
        (t*a+U*(t*i.val))/(U*M)%2^m := by
      unfold window rectangle
      rw [high,Nat.mul_add,mul_left_comm t U]
    simp_rw [same]
    have ht : t ≤ M := small.le.trans ((Nat.le_mul_of_pos_left _ hpos).trans_eq width.symm)
    have top : M ≤ t*(h*2^D) := by
      rw [width,size]
      exact (Nat.mul_le_mul_left _ (Nat.mul_le_mul_left _ large)).trans_eq (by ring)
    exact high_fibers _ S pos pM ht top

def rich (s : ℕ) (M j m D F P : ℕ) (Y : Outputs) (x : Fin (2^m) → ℕ) :=
  collision_room (2^m) M (2^s) (2^D*F) F (P*(2^s*2^D)) (∑ i, (used M j m Y x i).card)

/-- The finite reduction for a given shift, either half of the product,
arbitrary lists, and a first-operand rectangle of the indicated density. -/
theorem product_to_shift [NeZero m] (s : Fin m) {a : ℕ}
    (few : ∀ u v, (Y u v).card ≤ Q) (pos : 0 < U)
    (which : 2^j = U ∨ 2^j = U*M) (pM : 0 < M) (width : M = 2^s.val*(2^D*F))
    (enough : rich s.val M j m D F P Y (rectangle m U a)) :
    ∃ t c d, let V := fourTest m Y (rectangle m U a) (2^s.val) t c d
      P < (haveAnswer V s).card ∧ (pairs V).card ≤ 4*2^m*Q^4 := by
  let A := used M j m Y (rectangle m U a)
  have small (i) : A i ⊆ range M := filter_subset _ _
  have meets : collision_room (Fintype.card (Fin (2^m))) M (2^s.val) (2^D*F) F
      (P*(2^s.val*2^D)) (∑ i, (A i).card) := by
    rw [Fintype.card_fin]
    exact enough
  obtain ⟨t,c,d,ht,lo,no,mass⟩ := common_slope small (Nat.two_pow_pos _) width.le rfl meets
  refine ⟨t,c,d,?_,pair_limit few⟩
  have upper := window_density (a:=a) (commonInputs A (2^s.val) (t,c,d))
    pos which pM width rfl ht lo no
  exact Nat.lt_of_mul_lt_mul_right
    ((mass.trans_le upper).trans_le (Nat.mul_le_mul_right _ (many_yes s M j)))

end Knowing.Routing
