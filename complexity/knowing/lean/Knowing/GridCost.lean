import Knowing.Grid
import Knowing.TaylorPrice

/-! # A product evaluation lower bound with unrestricted messages -/

noncomputable section
namespace Knowing.Deform
open Finset Polynomial
open scoped Classical

variable {V F G : Type} [Fintype V] [DecidableEq V] [Field F] [Fintype G] [DecidableEq G]

/-- Charge at least n+1, all local assignments, all message words and one
layer of Taylor subsets. The orders may differ at every point. -/
def GridScheme (V F G : Type) [Fintype V] [DecidableEq V] [Field F]
    [DecidableEq G] (K : ℕ) :=
  let n := Fintype.card V
  n + 1 ≤ 2^K ∧
  ∃ (P : Finset V → Finset V → V → V → F[X]) (R : ℕ) (T : Finset F)
    (q r : F → ℕ) (u v : F → V → G) (site : F → V → V → G),
    (∀ x y i j, (P x y i j).eval 0 = if i ∈ x ∨ j ∈ y then 1 else 0) ∧
    (∀ x y i j, (P x y i j).natDegree ≤ R) ∧
    0 ∉ T ∧ Recovers T q (n*R) ∧
    (∀ t ∈ T, r t ≤ K ∧ n.choose (min (q t) (n/2)) ≤ 2^K) ∧
    (∀ t ∈ T, ∀ g, (fiber (u t) g).card ≤ K ∧ (fiber (v t) g).card ≤ K) ∧
    (∀ t ∈ T, ∀ j, Local (fun x i => P x ∅ i j) t (u t) (fun i => site t i j) (r t)) ∧
    (∀ t ∈ T, ∀ i, Local (fun y j => P ∅ y i j) t (v t) (site t i) (r t))

omit [Field F] in
private theorem units {K n R A : ℕ} {T : Finset F} {q r : F → ℕ}
    (low : 2*K^3 < n^2) (large : 2*K+2 ≤ n) (size : n+1 ≤ 2^K)
    (jets : n*R < ∑ t ∈ T, (q t + 1))
    (cost : ∀ t ∈ T, r t ≤ K ∧ n.choose (min (q t) (n/2)) ≤ 2^K)
    (bound : T.card * n ≤ 32*A*((∑ t ∈ T, r t) + 2*Nat.clog 2 (n+1)*(n*R))) :
    n ≤ 288*A*K := by
  let L := Nat.clog 2 (n+1)
  have small : L ≤ K := Nat.clog_le_of_le_pow size
  have pt (t) (ht : t ∈ T) : r t + 2*L*(q t+1) ≤ 9*K := by
    have h : L*q t ≤ 3*K := price low large (cost t ht).2
    linarith [(cost t ht).1]
  have a := sum_le_sum pt
  rw [sum_add_distrib, ← mul_sum, sum_const, smul_eq_mul] at a
  have tp : 0 < T.card := by
    by_contra! z
    rw [card_eq_zero.mp (by omega : T.card = 0),sum_empty] at jets
    omega
  apply Nat.le_of_mul_le_mul_left _ tp
  have c := Nat.add_le_add_left (Nat.mul_le_mul_left (2*L) jets.le) (∑ t ∈ T, r t)
  exact bound.trans ((Nat.mul_le_mul_left (32*A) (c.trans a)).trans_eq (by ring))

/-- The four charges cannot all be polynomial in the side of the grid. -/
theorem cubic {K : ℕ} (h : GridScheme V F G K) : Fintype.card V ^ 2 ≤ 663552 * K^3 := by
  obtain ⟨size,P,R,T,q,r,u,v,site,anchor,deg,outside,recov,cost,cap,left,right⟩ := h
  let n := Fintype.card V
  by_contra! no
  change 663552*K^3 < n^2 at no
  have kp : 0 < K := by
    by_contra! h0
    have k0 : K = 0 := by omega
    rw [k0,pow_zero] at size
    have e : n = 0 := by unfold n; omega
    simp [e] at no
  have large : 2*K+2 ≤ n := by
    by_contra! sm
    have a : n^2 ≤ (3*K)^2 := Nat.pow_le_pow_left (by omega) _
    nlinarith [Nat.pow_le_pow_right kp (by decide : 2 ≤ 3)]
  let A := Nat.sqrt (2*K) + 1
  have lo : 2*K ≤ A^2 := (Nat.lt_succ_sqrt' (2*K)).le
  have hi : A^2 ≤ 8*K := by
    have sq := Nat.sqrt_le' (2*K)
    unfold A
    nlinarith [Nat.sqrt_pos.mpr (show 0 < 2*K by omega)]
  have bound := grid P anchor deg (Nat.le_pow_clog (by decide : 1 < 2) (n+1)) T u v site r A
    (by unfold A; omega) (by
      intro t ht g
      obtain ⟨a,b⟩ := cap t ht g
      unfold n at large
      exact ⟨by omega,by omega,by omega⟩) left right
  have c := units (show 2*K^3 < n^2 by omega) large size (many outside recov) cost bound
  apply (Nat.not_le_of_lt no)
  calc
    _ ≤ (288*A*K)^2 := Nat.pow_le_pow_left c 2
    _ = 288^2*A^2*K^2 := by ring
    _ ≤ 288^2*(8*K)*K^2 := Nat.mul_le_mul_right _ (Nat.mul_le_mul_left _ hi)
    _ = _ := by ring

end Knowing.Deform
