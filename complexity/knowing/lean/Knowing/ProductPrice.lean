import Knowing.NoisyBatch
import Knowing.ProductUniform

/-! # A finite price bound starting from successful product lists on uniform pairs -/

noncomputable section
namespace Knowing.Routing
open Finset
open scoped Classical

variable {n : ℕ} [NeZero n] {P : ℕ} {γ : ℝ}

theorem pick_hits (s : Fin n) (V : Test (Fin n))
    (big : P < (haveAnswer V s).card) (short : (s.val : ℝ) ≤ γ*n) :
    ∃ x y : Fin (P+1) → Fin n → Bool, Function.Injective x ∧
      (∀ j, V (x j) (y j)) ∧ ∀ j, rate (move (rot s) (x j)) (y j) ≤ γ := by
  have card : Fintype.card (Fin (P+1)) ≤ Fintype.card (haveAnswer V s) := by
    rw [Fintype.card_fin,Fintype.card_coe]; exact big
  obtain ⟨e⟩ := Function.Embedding.nonempty_of_card_le card
  let x j := (e j).val
  have pick (j) : ∃ v, V (x j) v ∧ mismatch (move (rot s) (x j)) v ≤ s.val :=
    (mem_filter.mp (e j).property).2
  choose y hits using pick
  refine ⟨x,y,fun _ _ he => e.injective (Subtype.ext he),fun j => (hits j).1,?_⟩
  intro j
  rw [rate,Fintype.card_fin,div_le_iff₀ (Nat.cast_pos.mpr (NeZero.pos n))]
  exact (Nat.cast_le.mpr (hits j).2).trans short

variable {h q m : ℕ} [NeZero h] [NeZero q] [NeZero m]

/-- n is now the window length. M is the number of choices for each
operand. First average over both operands, then choose the multipliers
at each shift, and finally charge the resulting matches. -/
theorem product_bound {u d ℓ M U W K Q j A : ℕ} {Y : Outputs}
    {J : Type} [Fintype J] [DecidableEq J] [Nonempty J]
    {R L : ℕ} {D Z : ℝ}
    {S : Finset (Fin q)} {b : Fin n} {C : Finset (Slot q m → Bool)}
    (fits : h*q ≤ n)
    (few : ∀ x v, (Y x v).card ≤ Q) (pos : 0 < M) (size : M = U*2^n*W)
    (which : 2^j = U ∨ 2^j = U*M)
    (dense : U*W*K ≤ total_hits M j n Y)
    (parameters : ∀ t : S, let s := (amount fits t.val+b).val
      (s : ℝ) ≤ γ*n ∧ ∃ F, M = 2^s*(2^A*F) ∧
        collision_room (2^n) M (2^s) (2^A*F) F (P*(2^s*2^A)) K)
    (room : 4*n^2 ≤ Fintype.card J * u^2)
    (half : 0 ≤ 1-2*γ)
    (strong : 2*(u:ℝ) < ((h/m * d : ℕ) : ℝ) * (1-2*γ))
    (apart : ∀ x ∈ C, ∀ y ∈ C, x ≠ y → d ≤ mismatch x y)
    (stable : ∀ t : Fin q, Preserves C (layer m t))
    (enough : sparse_room (q*m) d ℓ L (2^n) (Fintype.card J) C.card (P+1) (4*2^n*Q^4))
    (hl : 0 < L) (hp : 0 < D)
    (supply : ∀ a, (∀ i, rectangle n U a i < M) → ∀ v c e : S → ℕ,
      SparseBudget (fun t => fourTest n Y (rectangle n U a)
        (2^(amount fits t.val+b).val) (v t) (c t) (e t)) (fun t => rot (amount fits t.val+b))
        (fun t => layer m t.val) rot J γ u C (tile n h) D Z R) :
    S.card * (D * Real.log L - Z) ≤ 2 * D * (q*m : ℕ) * R * Real.log 2 := by
  obtain ⟨a,small,success⟩ := uniform_product (D:=A) (P:=P) few pos size which dense
  let s (t : S) := amount fits t.val+b
  let V (t : S) := fourTest n Y (rectangle n U a) (2^(s t).val)
  have per (t : S) : ∃ v c e, P < (haveAnswer (V t v c e) (s t)).card ∧
      (pairs (V t v c e)).card ≤ 4*2^n*Q^4 := by
    obtain ⟨_,F,width,wide⟩ := parameters t
    exact success (s t) F width wide
  choose v c e big using per
  choose x y hits using fun t : S =>
    pick_hits (s t) (V t (v t) (c t) (e t)) (big t).1 (parameters t).1
  exact noisy_batch (x:=x) (y:=y) (X:=Fin (P+1)) (b:=b) (J:=J)
    (V:=fun t => V t (v t) (c t) (e t)) (ℓ:=ℓ) (H:=4*2^n*Q^4)
    fits (fun t => (hits t).1) (fun t => (hits t).2.1) (fun t => (hits t).2.2)
    (fun t => (big t).2) room half strong apart stable (by rwa [Fintype.card_fin])
    hl hp (supply a small v c e)

end Knowing.Routing
