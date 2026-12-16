import Knowing.ProductReduce

/-! # Averaging over the fixed bits of an operand -/

noncomputable section
namespace Knowing.Routing
open Finset
open scoped Classical

variable {m M U W j Q : ℕ} {Y : Outputs}

def blank (m U W : ℕ) (b : Fin U × Fin W) := b.1.val + U*(2^m)*b.2.val

theorem rect_small (size : M = U*2^m*W) (b : Fin U × Fin W) (i : Fin (2^m)) :
    rectangle m U (blank m U W b) i < M := by
  have lt : b.1.val+U*i.val < U*2^m := by
    have le := Nat.mul_le_mul_left U i.isLt
    rw [Nat.mul_succ] at le
    omega
  have h := Nat.mul_le_mul_left (U*2^m) b.2.isLt
  rw [Nat.mul_succ] at h
  unfold rectangle blank
  omega

theorem select_rectangle (f : ℕ → ℕ) (pos : 0 < M) (size : M = U*2^m*W) :
    ∃ a, (∀ i, rectangle m U a i < M) ∧
      ∑ u : Fin M, f u.val ≤ U*W*∑ i, f (rectangle m U a i) := by
  have p : 0 < U := Nat.pos_of_ne_zero fun e => by simp [e] at size; omega
  have q : 0 < W := Nat.pos_of_ne_zero fun e => by simp [e] at size; omega
  have : Nonempty (Fin U) := ⟨⟨0,p⟩⟩
  have : Nonempty (Fin W) := ⟨⟨0,q⟩⟩
  let index (u : Fin M) : (Fin U × Fin W) × Fin (2^m) :=
    ((⟨u.val%U,Nat.mod_lt _ p⟩,⟨u.val/(U*2^m),by
      rw [Nat.div_lt_iff_lt_mul (Nat.mul_pos p (Nat.two_pow_pos _)),Nat.mul_comm W,← size]
      exact u.isLt⟩),⟨u.val/U % (2^m),Nat.mod_lt _ (Nat.two_pow_pos _)⟩)
  let value (z : (Fin U × Fin W) × Fin (2^m)) :=
    rectangle m U (blank m U W z.1) z.2
  have back (u : Fin M) : value (index u) = u.val := by
    change u.val%U + U*2^m * (u.val/(U*2^m)) + U*(u.val/U % (2^m)) = _
    calc
      _ = u.val%U + U*(u.val/U % 2^m + 2^m*(u.val/U / 2^m)) := by
        rw [Nat.div_div_eq_div_mul]
        ring
      _ = _ := by rw [Nat.mod_add_div,Nat.mod_add_div]
  have inj : Function.Injective index := fun u v e =>
    Fin.ext (by rw [← back u,← back v,e])
  let mass (b : Fin U × Fin W) := ∑ i, f (rectangle m U (blank m U W b) i)
  obtain ⟨b,_,hi⟩ := univ.exists_max_image mass univ_nonempty
  refine ⟨_,rect_small size b,?_⟩
  calc
    _ ≤ ∑ z, f (value z) := by
      exact sum_le_sum_of_injOn index inj.injOn (subset_univ _) (fun u _ => by rw [back])
        (fun _ _ _ => Nat.zero_le _)
    _ = ∑ z, mass z := Fintype.sum_prod_type _
    _ ≤ U*W*mass b := by simpa using sum_le_card_nsmul univ _ _ hi

def total_hits (M j m : ℕ) (Y : Outputs) :=
  ∑ u : Fin M, ((range M).filter fun v => window j m (v*u.val) ∈ Y u.val v).card

/-- A single first-operand rectangle may be used for all shifts. K is
a lower bound on the sum of success counts in that rectangle. -/
theorem uniform_product [NeZero m] {D P K : ℕ}
    (few : ∀ u v, (Y u v).card ≤ Q) (pos : 0 < M) (size : M = U*2^m*W)
    (which : 2^j = U ∨ 2^j = U*M)
    (dense : U*W*K ≤ total_hits M j m Y) :
    ∃ a, (∀ i, rectangle m U a i < M) ∧
      ∀ (s : Fin m) (F : ℕ), M = 2^s.val*(2^D*F) →
      collision_room (2^m) M (2^s.val) (2^D*F) F (P*(2^s.val*2^D)) K →
      ∃ t c d, let V := fourTest m Y (rectangle m U a) (2^s.val) t c d
        P < (haveAnswer V s).card ∧ (pairs V).card ≤ 4*2^m*Q^4 := by
  obtain ⟨a,small,high⟩ := select_rectangle
    (fun u => ((range M).filter (fun v => window j m (v*u) ∈ Y u v)).card) pos size
  have p : 0 < U := Nat.pos_of_ne_zero fun e => by simp [e] at size; omega
  have q : 0 < W := Nat.pos_of_ne_zero fun e => by simp [e] at size; omega
  have meets : K ≤ ∑ i, (used M j m Y (rectangle m U a) i).card :=
    Nat.le_of_mul_le_mul_left (dense.trans high) (Nat.mul_pos p q)
  refine ⟨a,small,?_⟩
  intro s F width room
  exact product_to_shift s few p which pos width
    (lt_of_lt_of_le room (Nat.pow_le_pow_left meets 4))

end Knowing.Routing
