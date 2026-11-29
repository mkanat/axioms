import RelationalCrypto.Models.OfMeasure
import Mathlib.Tactic.Linarith
import Mathlib.Tactic.Ring
import Mathlib.Data.Rat.Lemmas
import Mathlib.Tactic.NormNum.IsSquare

/-! A coordinate model over the rationals. The encoding takes a supplied rational and
returns finite strings of marks. The plane uses rational arithmetic to rank pairs and
construct an equilateral triangle on each nonzero base. -/

namespace RelationalCrypto.RatioPlane

/-- A signed ratio represented by three finite strings of marks. The denominator includes
one distinguished mark, so it is always positive. -/
structure Record (P : Type*) where
  positive : List P
  negative : List P
  firstDenominatorMark : P
  remainingDenominator : List P

def Record.value {P : Type*} (r : Record P) : ℚ :=
  (r.positive.length - (r.negative.length : ℚ)) / (r.remainingDenominator.length + 1)

/-- One creation suffices as the alphabet for all of the strings. -/
def record {P : Type*} (mark : P) (q : ℚ) : Record P where
  positive := List.replicate q.num.toNat mark
  negative := List.replicate (-q.num).toNat mark
  firstDenominatorMark := mark
  remainingDenominator := List.replicate (q.den - 1) mark

theorem value_record {P : Type*} (mark : P) (q : ℚ) : (record mark q).value = q := by
  simp only [Record.value, record, List.length_replicate]
  have hnum : ((q.num.toNat : ℤ) - ((-q.num).toNat : ℤ)) = q.num := by omega
  have hden : q.den - 1 + 1 = q.den := by have := q.pos; omega
  have hnum' : (q.num.toNat : ℚ) - ((-q.num).toNat : ℚ) = q.num := by exact_mod_cast hnum
  rw [hnum', ← Nat.cast_one (R := ℚ), ← Nat.cast_add, hden, q.num_div_den]

abbrev Point := ℚ × ℚ

/-- Squared separation for a basis whose two unit vectors and their difference have
equal length. The formula is defined using only signed ratio arithmetic. -/
def normSq (u v : ℚ) := u^2 + u*v + v^2

def separation (p : Point × Point) := normSq (p.2.1 - p.1.1) (p.2.2 - p.1.2)

private theorem normSq_pos {u v : ℚ} (h : u ≠ 0 ∨ v ≠ 0) : 0 < normSq u v := by
  unfold normSq
  rcases h with hu | hv
  · nlinarith [sq_pos_of_ne_zero hu, sq_nonneg (u + 2*v)]
  · nlinarith [sq_pos_of_ne_zero hv, sq_nonneg (2*u + v)]

def comparison : Comparison Point :=
  Comparison.ofMeasure separation
    (by intro a b; dsimp [separation, normSq]; ring)
    (by simp [separation, normSq])
    (by
      intro a b h
      have h' : b.1 - a.1 ≠ 0 ∨ b.2 - a.2 ≠ 0 := by
        by_contra! both
        exact h (Prod.ext (sub_eq_zero.mp both.1).symm (sub_eq_zero.mp both.2).symm)
      simpa [separation, normSq] using normSq_pos h')

theorem congruent_iff {p q : Point × Point} :
    comparison.Congruent p q ↔ separation p = separation q := by
  change (¬ separation p < separation q) ∧ (¬ separation q < separation p) ↔ _
  simp only [not_lt, le_antisymm_iff, and_comm]

/-- Rotate the displacement (u,v) to (-v,u+v), then translate it back to the first vertex. -/
def third (a b : Point) : Point :=
  let u := b.1 - a.1
  let v := b.2 - a.2
  (a.1 - v, a.2 + u + v)

theorem third_equidistant (a b : Point) :
    comparison.Congruent (a, third a b) (a,b) ∧ comparison.Congruent (b, third a b) (a,b) := by
  constructor <;> apply congruent_iff.mpr <;> dsimp [separation, normSq, third] <;> ring

/-- An equilateral triangle with three distinct vertices, constructed on a given base. -/
theorem equilateral {a b : Point} (hab : a ≠ b) :
    ∃ x : Point, x ≠ a ∧ x ≠ b ∧ comparison.Congruent (a,x) (a,b) ∧
                                  comparison.Congruent (b,x) (a,b) := by
  obtain ⟨h₁,h₂⟩ := third_equidistant a b
  refine ⟨third a b, ?_, ?_, h₁, h₂⟩
  · intro h
    rw [h] at h₁
    exact hab (comparison.congruent_diagonal_iff.mp (comparison.congruent_equivalence.symm h₁))
  · intro h
    rw [h] at h₂
    exact hab (comparison.congruent_diagonal_iff.mp (comparison.congruent_equivalence.symm h₂))

/-- The diagonal runs from the center to an exterior point, but the unit circle has
no rational point on it in this direction. Its intersection would require a square root. -/
theorem unit_circle_misses_diagonal :
    ¬ ∃ t : ℚ, comparison.Congruent ((0,0),(t,t)) ((0,0),(1,0)) := by
  rintro ⟨t, h⟩
  have heq := congruent_iff.mp h
  simp [separation, normSq] at heq
  have square : IsSquare (3 : ℚ) := ⟨3*t, by nlinarith only [heq]⟩
  exact (by norm_num : ¬ IsSquare (3 : ℕ)) (Rat.isSquare_natCast_iff.mp square)

end RelationalCrypto.RatioPlane
