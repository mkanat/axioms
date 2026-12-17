import Knowing.DyadicCrowd

/-! # An inverse polynomial chance of detecting collisions with adversarial witnesses -/

noncomputable section
namespace Knowing.PublicFilter
open Finset
open scoped Classical

variable {X Y Ω Ψ : Type} [Fintype Ω] [Fintype Ψ] {p : ℕ}
variable (f : X → Y) (S : Finset X)

/-- At some scale the probability of a successful test is at least
the fraction of inputs with another preimage divided by 16p. -/
theorem detection (size : S.card = 2^p) (j : Fin p)
    (big : (shared f S).card ≤ p * mass f S (layer f S j.val))
    (F : Screen X Ω (2^j.val)) (H : Screen Y Ψ (2^(p-(j.val+1)))) :
    (shared f S).card * Fintype.card (Ψ × Ω × Ω) ≤
      16*p*S.card * (accepts F H f S).card := by
  have pass := bucket F H f S _ (layer_few f S size j) (fun z hz =>
    (bracket f S hz).1)
  calc
    _ ≤ p*(2*(2*2^j.val)*(layer f S j.val).card)*Fintype.card (Ψ × Ω × Ω) :=
      Nat.mul_le_mul_right _ (big.trans (Nat.mul_le_mul_left _ (layer_mass f S _).2))
    _ = (p*(2*(2*2^j.val)))*((layer f S j.val).card*Fintype.card (Ψ × Ω × Ω)) := by ring
    _ ≤ (p*(2*(2*2^j.val)))*(8*2^(p-(j.val+1))*(accepts F H f S).card) :=
      Nat.mul_le_mul_left _ pass
    _ = _ := by
      conv_rhs => rw [← volume S size j]
      ring

/-- At every scale the probability that any permitted pair can have
a bad endpoint is at most four times the bad fraction. -/
theorem cover_error (size : S.card = 2^p) (j : Fin p)
    (F : Screen X Ω (2^j.val)) (H : Screen Y Ψ (2^(p-(j.val+1)))) (B : Finset X) :
    S.card * (risk F H f B).card ≤ 4*B.card*Fintype.card (Ψ × Ω × Ω) := by
  rw [← volume S size j]
  linarith only [corruption F H f B]

/-- A label read by comparing inputs. Outside the exceptional set, the
compressed value determines this single bit, without computing that bit. -/
def determines (bit : X → Bool) (B : Finset X) :=
  ∀ x ∈ S, ∀ y ∈ S, f x = f y → x ∉ B → y ∉ B → bit x = bit y

theorem wrong_label {k d : ℕ} {F : Screen X Ω k} {H : Screen Y Ψ d}
    {L : Type} (bit : L → X → Bool) (truth answer : L)
    {B : Finset X} (ok : determines f S (bit truth) B)
    {w : Ψ × Ω × Ω} (safe : w ∉ risk F H f B)
    {x y : X} (hx : x ∈ S) (hy : y ∈ S)
    (same : f x = f y) (out : w.1 ∈ H.pass (f x))
    (left : w.2.1 ∈ F.pass x) (right : w.2.2 ∈ F.pass y)
    (diff : bit answer x ≠ bit answer y) : answer ≠ truth := by
  intro eq
  obtain ⟨a,b⟩ := endpoint F H f same out left right safe
  exact diff (eq.symm ▸ ok x hx y hy same a b)

end Knowing.PublicFilter
