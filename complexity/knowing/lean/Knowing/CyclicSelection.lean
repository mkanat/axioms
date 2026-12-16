import Knowing.GapRotate
import Knowing.ShiftBound

/-! # Sampling a family of actual cyclic shifts -/

noncomputable section
namespace Knowing.Routing
open Finset
open scoped Classical

variable {n m r q k u : ℕ} [NeZero n] [NeZero r]

theorem fair_rot (i : Fin n) : Function.Bijective (fun g => rot g i) :=
  (Equiv.addLeft i).bijective

theorem rot_compat {J : Type} (s : Fin n) (w : J → Fin n) :
    Compatible (rot s) (rot ∘ w) := by
  intro j x
  funext i
  change x (i + -s + -w j) = x (i + -w j + -s)
  rw [add_right_comm]

theorem offset (b s : Fin n) (v : Fin n → Bool) :
    move (rot (s+b)) v = move (rot b) (move (rot s) v) := by
  funext i
  change v (i + -(s+b)) = v (i + -b + -s)
  rw [neg_add_rev,add_assoc]

theorem layout (b : Fin n) (hm : 0 < m) (size : m*q ≤ n)
    (t : Fin q) (v : Fin r → Bool) :
    move (rot (residue n (m*t.val)+b)) (repeatTo n (move (off m r t).symm v)) =
    move (rot b) (pick (residue n (m*t.val)) v) := by
  have le := lt_of_lt_of_le (Nat.mul_lt_mul_of_pos_left t.isLt hm) size
  have h : off m r t = rot (residue r (residue n (m*t.val)).val) := by
    simp only [off,residue,Nat.mod_eq_of_lt le]
  rw [offset,h,wire_pair]

theorem sample_offsets (A : Finset (Fin n)) (f : Fin q → Fin n) :
    ∃ b : Fin n, q*A.card ≤
      n * (univ.filter fun t => f t + b ∈ A).card := by
  let S b := univ.filter fun t => f t + b ∈ A
  have count t : (univ.filter fun b => f t + b ∈ A).card = A.card := by
    rw [card_filter]
    refine (Fintype.sum_equiv (Equiv.addLeft (f t)) _
      (fun z => if z ∈ A then 1 else 0) (fun _ => rfl)).trans ?_
    rw [← card_filter,filter_mem_eq_inter,univ_inter]
  have all : ∑ b, (S b).card = q*A.card := by
    simp only [S,card_filter]
    rw [sum_comm]
    simp only [← card_filter,count,sum_const,card_univ,Fintype.card_fin,smul_eq_mul]
  obtain ⟨b,_,best⟩ := univ.exists_max_image (fun b => (S b).card) univ_nonempty
  refine ⟨b,?_⟩
  rw [← all]
  simpa [S] using sum_le_card_nsmul univ _ _ best

omit [NeZero n] in
theorem separated_repeats {C : Finset (Fin r → Bool)}
    (strong : ∀ x ∈ C, ∀ y ∈ C, x ≠ y → k+u < n/r * mismatch x y) :
    Separates C (repeatTo n) (k+u) := by
  intro x hx y hy bd
  by_contra e
  exact (strong x hx y hy e).not_ge ((repeats x y).trans bd)


/-- Concrete form for offsets b + mt modulo n. The code has length r.
The predicate V is one relation for each selected offset. -/
theorem cyclic_bound {J X : Type} [Fintype J] [DecidableEq J] [Nonempty J]
    [Fintype X] [Nonempty X] {R L : ℕ} {D W : ℝ}
    {S : Finset (Fin q)} {b : Fin n} {V : S → Test (Fin n)}
    {C : Finset (Fin r → Bool)}
    {x y : S → X → Fin n → Bool}
    (hm : 0 < m) (size : m*q ≤ r)
    (inj : ∀ t, Function.Injective (x t)) (ok : ∀ t z, V t (x t z) (y t z))
    (sound : ∀ t, Sound (V t) (rot (residue n (m*t.val.val)+b)) k)
    (half : 2*(k+u) < n) (room : 4*n^2 ≤ Fintype.card J * u^2)
    (strong : ∀ x ∈ C, ∀ y ∈ C, x ≠ y → k+u < n/r * mismatch x y)
    (stable : ∀ t : Fin q, Preserves C (off m r t))
    (enough : 2 * (2^n)^Fintype.card J * L ≤ C.card * Fintype.card X^Fintype.card J)
    (hl : 0 < L) (hp : 0 < D)
    (supply : Budget V (fun t => rot (residue n (m*t.val.val)+b))
      (fun t => off m r t.val) rot J u C (repeatTo n) D W R) :
    S.card * (D * Real.log L - W) ≤ 2 * D * r * R * Real.log 2 := by
  have d : Distinct (fun (t : S) i => off m r t.val i) :=
    fun i _ _ he => Subtype.ext (no_repeat hm size i he)
  have hN : 2*(k+u) < Fintype.card (Fin n) := by rw [Fintype.card_fin]; exact half
  have hroom : 4*(Fintype.card (Fin n))^2 ≤ Fintype.card J * u^2 := by
    rw [Fintype.card_fin]; exact room
  have e := shift_bound (N:=Fin n) (T:=S) (I:=Fin r) (G:=Fin n) (X:=X) (L:=L) (k:=k) (D:=D) (σ:=fun t : S => rot (residue n (m*t.val.val)+b)) (J:=J)
      (τ:=rot) (ρ:=fun t : S => off m r t.val) (V:=V) (x:=x) (y:=y) (u:=u)
      (C:=C) (E:=repeatTo n) (R:=R) (W:=W)
      fair_rot (fun _ w => rot_compat _ w) d inj ok sound
      hN hroom (separated_repeats (k:=k) (u:=u) (n:=n) strong) (fun t => stable t.val)
      (by rwa [Fintype.card_fin]) hl hp supply
  rw [Fintype.card_coe,Fintype.card_fin] at e
  exact e

end Knowing.Routing
