import ReasonSpace.Consequences.Decisions.Ranks
import ReasonSpace.Representation.Drawing

/-! An optional witness for the expressive power of individual decisions.
A fresh individual records one binary choice and one unique predecessor.
The numbers in this file certify orders. They are never queried. -/
noncomputable section
namespace ReasonAlgorithm

variable {I : Type} [DecidableEq I]

def link (a b x : I) (flag : Bool) (m : ℝ) (z : I) :=
  if z = a ∨ z = x then m+2 else if z = b ∧ flag = true then m+1 else m+3

def extend (r : I → I → ℝ) (a b x : I) (flag : Bool) (m : ℝ) :
    Option I → Option I → ℝ
  | some i, some j => r i j
  | none, some z | some z, none => link a b x flag m z
  | none, none => 0

variable (r : I → I → ℝ) (a b x : I) (flag : Bool) (m : ℝ)

theorem symmetric (sym : ∀ i j, r i j = r j i) :
    ∀ i j, extend r a b x flag m i j = extend r a b x flag m j i := by
  rintro (_|i) (_|j) <;> first | rfl | exact sym i j

theorem unique_previous (z : I) (ne : z ≠ a) :
    extend r a b x flag m none (some z) = extend r a b x flag m none (some a) ↔ z = x := by
  simp only [extend,link,ne,false_or,true_or,↓reduceIte]
  split_ifs <;> simp_all

theorem choice (ba : b ≠ a) (bx : b ≠ x) :
    extend r a b x flag m none (some b) < extend r a b x flag m none (some a) ↔
      flag = true := by
  cases flag <;> simp [extend,link,ba,bx]; linarith

theorem preserve (bound : ∀ i j, r i j ≤ m) (z : I) :
    extend r a b x flag m (some z) (some a) < extend r a b x flag m (some z) none := by
  simp only [extend,link]
  split_ifs <;> linarith [bound z a]

omit [DecidableEq I] in
theorem compatible [Fintype I] (sym : ∀ i j, r i j = r j i) :
    ∃ p : I → EuclideanSpace ℝ (I ⊕ (I × I)), Function.Injective p ∧
      ∀ i j k l, i ≠ j → k ≠ l →
        (dist (p i) (p j) ≤ dist (p k) (p l) ↔ r i j ≤ r k l) := by
  obtain ⟨p,h,g⟩ := ReasonSpace.all_orders r sym
  exact ⟨p,h.injective,g⟩

end ReasonAlgorithm
