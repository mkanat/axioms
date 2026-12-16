import Knowing.SparsePrice
import Knowing.BatchSlots

/-! # The price bound for sparse relations with possibly wrong answers -/

noncomputable section
namespace Knowing.Routing
open Finset
open scoped Classical

variable {n h q m : ℕ} [NeZero n] [NeZero h] [NeZero q] [NeZero m]

/-- With the explicit two-choice wiring on interleaved words. -/
theorem noisy_batch {u d ℓ H : ℕ} {γ : ℝ} {J X : Type} [Fintype J] [DecidableEq J] [Nonempty J]
    [Fintype X] [Nonempty X] {R L : ℕ} {D W : ℝ}
    {S : Finset (Fin q)} {b : Fin n} {V : S → Test (Fin n)}
    {C : Finset (Slot q m → Bool)}
    {x y : S → X → Fin n → Bool}
    (fits : h*q ≤ n)
    (inj : ∀ t, Function.Injective (x t)) (ok : ∀ t z, V t (x t z) (y t z))
    (close : ∀ t z, rate (move (rot (amount fits t.val+b)) (x t z)) (y t z) ≤ γ)
    (few : ∀ t, (pairs (V t)).card ≤ H)
    (room : 4*n^2 ≤ Fintype.card J * u^2)
    (half : 0 ≤ 1-2*γ)
    (strong : 2*(u:ℝ) < ((h/m * d : ℕ) : ℝ) * (1-2*γ))
    (apart : ∀ x ∈ C, ∀ y ∈ C, x ≠ y → d ≤ mismatch x y)
    (stable : ∀ t : Fin q, Preserves C (layer m t))
    (enough : sparse_room (q*m) d ℓ L (2^n) (Fintype.card J) C.card (Fintype.card X) H)
    (hl : 0 < L) (hp : 0 < D)
    (supply : SparseBudget V (fun t => rot (amount fits t.val+b))
      (fun t => layer m t.val) rot J γ u C (tile n h) D W R) :
    S.card * (D * Real.log L - W) ≤ 2 * D * (q*m : ℕ) * R * Real.log 2 := by
  have di : Distinct (fun (t : S) i => layer m t.val i) :=
    fun i _ _ he => Subtype.ext (distinct_layer i he)
  have hroom : 4*(Fintype.card (Fin n))^2 ≤ Fintype.card J * u^2 := by
    rw [Fintype.card_fin]; exact room
  have sep : UniquelySpaced C (tile n h) γ u := by
    intro v hv z hz bd
    by_contra e
    have far : h/m * d ≤ mismatch (tile n h v) (tile n h z) :=
      (Nat.mul_le_mul_left _ (apart _ hv _ hz e)).trans (tile_distance fits v z)
    exact strong.not_ge ((mul_le_mul_of_nonneg_right (Nat.cast_le.mpr far) half).trans bd)
  have eq := sparse_bound (N:=Fin n) (T:=S) (I:=Slot q m) (G:=Fin n) (X:=X)
      (σ:=fun t : S => rot (amount fits t.val+b)) (J:=J)
      (τ:=rot) (ρ:=fun t : S => layer m t.val) (V:=V) (x:=x) (y:=y) (u:=u)
      (C:=C) (E:=tile n h) (R:=R) (W:=W) (L:=L) (d:=d) (m:=ℓ) (D:=D)
      fair_rot (fun _ w => rot_compat _ w) di inj ok close few
      hroom sep (fun t => stable t.val) apart
      (by simpa only [Slot,Fintype.card_prod,Fintype.card_fin] using enough) hl hp supply
  simpa only [Fintype.card_coe,Slot,Fintype.card_prod,Fintype.card_fin] using eq

end Knowing.Routing
