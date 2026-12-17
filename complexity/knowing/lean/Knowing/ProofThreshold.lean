import Knowing.PrefixGap

/-! # A polynomial grid family with exponentially many distinct consequences -/

noncomputable section
namespace Knowing.PrefixProof
open Finset
open scoped Classical

variable {p d : ℕ}

def side (p d : ℕ) := 4*(d+2)*p

theorem room_for_layers (large : 8*(d+2)^2+1 < p) :
    2*((d+2)*side p d*p^d) + p^d < p^(d+2) := by
  have pos : 0 < p := by omega
  calc
    _ ≤ ((8*(d+2)^2+1)*p)*p^d := by
      unfold side
      nlinarith [Nat.mul_le_mul_right (p^d) pos]
    _ < (p*p)*p^d := Nat.mul_lt_mul_of_pos_right
      (Nat.mul_lt_mul_of_pos_right large pos) (by positivity)
    _ = _ := by rw [pow_add]; ring

def family (p d : ℕ) (large : 8*(d+2)^2+1 < p) :
    Layout (Cell p (d+2) (side p d)) Bits :=
  have pos : 0 < p := by omega
  gridLayout p (d+2) (side p d) p (p^d)
    (show 0 < (d+2)*side p d by unfold side; positivity)
    (by unfold side; positivity) (by unfold side; exact le_of_eq (by ring))
    (room_for_layers large)

theorem threshold {a w n : ℕ} (width : 3*a < w) (short : n ≤ 2^a) :
    n * (3/4:ℝ)^w < 1 := by
  calc
    _ ≤ (2:ℝ)^a * (3/4)^(3*a+1) := mul_le_mul (by exact_mod_cast short)
      (pow_le_pow_of_le_one (by norm_num) (by norm_num) width) (by positivity) (by positivity)
    _ = (2*(3/4:ℝ)^3)^a * (3/4) := by rw [pow_succ,pow_mul,← mul_assoc,← mul_pow]
    _ ≤ 1 * (3/4:ℝ) := mul_le_mul_of_nonneg_right
      (pow_le_one₀ (by norm_num) (by norm_num)) (by norm_num)
    _ < 1 := by norm_num

/-- The source has a solution if a short two-premise semantic refutation
exists for any formula that projects to this grid. -/
theorem short_implies_possible {V : Type} {large : 8*(d+2)^2+1 < p}
    {σ : V → Bool ⊕ Wire (family p d large)} {root : ↥(family p d large).rows}
    {menu : Finset ℕ} {enabled : ℕ → Bool} {F : ℕ → Clause ℕ}
    {H pool : Finset (Clause V)} {a : ℕ}
    (project : ∀ c ∈ H, Projects σ root menu enabled F c)
    (proof : ByTwo H pool ∅) (width : 3*a < p^d) (short : pool.card ≤ 2^a) :
    Possible menu enabled F := by
  by_contra no
  have wide : 1 ≤ (family p d large).w := show 1 ≤ p^d by omega
  have writes : Writes (family p d large) := fun _ _ _ => rfl
  exact (threshold width short).not_ge (prefix_length wide writes project no proof)

/-- Column transcription of the eight-variable enforcer of Zhang, Peitl
and Szeider, Appendix A.1. Use its first variable as a false padding literal. -/
def pin (a b c d e f g h : Bool) : Bool :=
  (!a || !d || !h) && (!b || !f || !h) && (!a || !f || h) && (!d || !g || h) &&
  (!c || !e || g) && (!b || e || f) && (!c || d || !g) && (c || !e || f) &&
  (b || e || g) && (b || c || d)

theorem pin_valid : pin false false false true false false true true = true ∧
    ∀ a b c d e f g h, pin a b c d e f g h = true → a = false := by
  decide

end Knowing.PrefixProof
