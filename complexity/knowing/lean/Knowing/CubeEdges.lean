import Knowing.Copies
import Mathlib.LinearAlgebra.Matrix.GeneralLinearGroup.Card
import Mathlib.Data.ZMod.Basic
import Mathlib.Algebra.Field.ZMod

/-! # Induced matchings with one edge of each color -/

noncomputable section
namespace Knowing.Packing
open Finset Inversions
open scoped Classical

open Module

abbrev Color (t : ℕ) := Fin t → ZMod 2
abbrev Point (t : ℕ) := Fin t → Color t
def tone {t : ℕ} (x : Point t) := ∑ i, x i
abbrev Directions (t : ℕ) := {d : Point t // LinearIndependent (ZMod 2) d}
abbrev Roots (t : ℕ) := {x : Point t // tone x = 0}
abbrev Tile (t : ℕ) := Directions t × Roots t

variable {t : ℕ}

def basis (d : Directions t) := basisOfPiSpaceOfLinearIndependent d.property

def part (d : Directions t) (s : Color t) : Point t :=
  fun i => (basis d).repr s i • d.val i

def firstEnd (p : Tile t) (s : Color t) := p.2.val + part p.1 s
def otherEnd (p : Tile t) (s : Color t) := firstEnd p s + p.1.val

theorem tone_add (a b : Point t) : tone (a+b) = tone a + tone b := by simp [tone,sum_add_distrib]

theorem tone_part (d : Directions t) (s : Color t) : tone (part d s) = s := by
  simpa [basis,tone,part] using (basis d).sum_repr s

@[simp] theorem tone_first (p : Tile t) (s : Color t) : tone (firstEnd p s) = s := by
  rw [firstEnd,tone_add,p.2.property,zero_add,tone_part]

theorem tone_other (p : Tile t) (s : Color t) : tone (otherEnd p s) = s + tone p.1.val := by
  rw [otherEnd,tone_add,tone_first]

theorem differ (p : Tile t) (s : Color t) (j : Fin t) :
    firstEnd p s j ≠ otherEnd p s j := by
  simp [otherEnd,p.1.property.ne_zero j]

theorem opposite (p : Tile t) {s z : Color t}
    (distinct : ∀ j, firstEnd p s j ≠ otherEnd p z j) : s = z := by
  apply (basis p.1).repr.injective
  ext j
  by_contra neq
  have bit : ∀ i j : ZMod 2, i ≠ j → i = j + 1 := by decide
  apply distinct j
  simp only [otherEnd,firstEnd,part,Pi.add_apply,bit _ _ neq,add_smul,one_smul,add_assoc]

theorem recover_edge {p q : Tile t} {s z : Color t}
    (l : firstEnd p s = firstEnd q z) (r : otherEnd p s = otherEnd q z) :
    p = q ∧ s = z := by
  have a : s = z := by simpa using congrArg tone l
  subst z
  have b : p.1 = q.1 := by
    apply Subtype.ext
    rw [otherEnd,otherEnd,l] at r
    exact add_left_cancel r
  rw [firstEnd,firstEnd,b] at l
  exact ⟨Prod.ext b (Subtype.ext (add_right_cancel l)),rfl⟩

/-- No diagonal edge in any tile ever joins unmatched ends of another tile. -/
theorem isolated {p q : Tile t} {s z u : Color t}
    (l : firstEnd p s = firstEnd q u) (r : otherEnd p z = otherEnd q u) :
    s = z ∧ p = q ∧ s = u := by
  have a : s = z := opposite p (by rw [l,r]; exact differ q u)
  subst z
  exact ⟨rfl,recover_edge l r⟩

end Knowing.Packing
