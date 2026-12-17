import Knowing.HardPieces

/-! # A collision certifies a wrong answer without running the decoder -/

noncomputable section
namespace Knowing.ProofCode
open Finset
open scoped Classical

variable {V I T Y Z : Type} [DecidableEq V] {a b w : ℕ}

/-- The hidden coordinate controls the proof budget. In the application
the formula has one optional clause per table coordinate. -/
structure ReadBit (V I T : Type) [DecidableEq V] (a w : ℕ) where
  form : (T → Bool) → Finset (Line V)
  key : T
  unsat : ∀ s, Unsat (form s)
  easy : ∀ s, s key = true → Small (form s) a
  tough : ∀ s, s key = false → Nonempty (Pieces (form s) I w)

/-- Correctness on the promise. No restriction on the set of accepted
strings, nor on what is done outside the two parts of the promise. -/
structure Separates (code : Finset (Line V) → Z) (accept : Set Z) (a b : ℕ) : Prop where
  yes : ∀ F, Small F a → code F ∈ accept
  no : ∀ F, Unsat F → Large F b → code F ∉ accept

variable (B : ReadBit V I T a w) {code : Finset (Line V) → Z} {accept : Set Z}

theorem ReadBit.test (ok : Separates code accept a b) (gap : 3*b < w) (s : T → Bool) :
    code (B.form s) ∈ accept ↔ s B.key = true := by
  refine ⟨fun h => ?_,fun t => ok.yes _ (B.easy s t)⟩
  cases eq : s B.key with
  | true => rfl
  | false => exact False.elim (ok.no _ (B.unsat s) ((B.tough s eq).some.large gap) h)

theorem ReadBit.wrong (ok : Separates code accept a b) (gap : 3*b < w)
    {s t : T → Bool} (collision : code (B.form s) = code (B.form t))
    {point : T} (diff : s point ≠ t point) : point ≠ B.key := by
  rintro rfl
  apply diff
  apply Bool.eq_iff_iff.mpr
  rw [← B.test ok gap,← B.test ok gap,collision]

/-- An address can be represented by multiple labels. Any representation
of a differing position is a wrong label for this request. -/
theorem wrong_label (ok : Separates code accept a b) (gap : 3*b < w)
    {read : Y → T} {y : Y} (true_key : read y = B.key)
    (all : Function.Surjective read)
    {s t : T → Bool} (ne : s ≠ t) (collision : code (B.form s) = code (B.form t)) :
    (∃ z, s (read z) ≠ t (read z)) ∧ ∀ z, s (read z) ≠ t (read z) → z ≠ y := by
  constructor
  · by_contra! h
    apply ne
    funext u
    obtain ⟨z,rfl⟩ := all u
    exact h z
  · rintro z diff rfl
    exact B.wrong ok gap collision diff true_key

end Knowing.ProofCode
