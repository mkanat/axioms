import Inference.Descriptions
import Mathlib.Data.Finset.Sort

/-! Shortest reverse inference with individual Similarity questions.
A question has one canonical orientation. A set of answers consists of a
set of questions together with the comparisons induced by a rank function. -/

namespace Reverse
open Finset Inference

abbrev V := Finset ℕ
abbrev Q := V × V

/-- Two different differences with a common Entity give one question.
Sorting the two endpoint lists fixes its orientation independently of ranks. -/
def questions (D : Finset V) : Finset Q :=
  (D ×ˢ D).filter fun e => e.1.sort (· ≤ ·) < e.2.sort (· ≤ ·) ∧ ¬ Disjoint e.1 e.2

def diffs (n : ℕ) := Individual.differences (range n)

/-- Number of questions less the cost of connecting all differences, for n ≥ 3. -/
def capacity (n : ℕ) := (n-3) * n.choose 2 + 1

/-- The target answers come from r. A possible reconstruction assigns the
prior answers according to s, which must be a consistent extension. -/
def RankReconstructs (n : ℕ) (r s : V → ℝ) (T K : Finset Q) : Prop :=
  K ⊆ questions (diffs n) \ T ∧ Agrees r s T ∧ Describes s K T

/-- Uniqueness includes the actual answers, even if their ranking can vary. -/
def RankUniqueShortest (n : ℕ) (r : V → ℝ) (T K : Finset Q) : Prop :=
  RankReconstructs n r r T K ∧
  ∀ (s : V → ℝ) (L : Finset Q), RankReconstructs n r s T L →
    L.card ≤ K.card → L = K ∧ Agrees r s K

/-- Some set of k target answers has exactly one shortest reconstruction.
Both targets and prior answers are restricted to the first n Entities. -/
def RankPossible (n k : ℕ) : Prop :=
  ∃ (T K : Finset Q) (r : V → ℝ), T ⊆ questions (diffs n) ∧ T.card = k ∧ RankUniqueShortest n r T K

/-- There is a spanning tree whose removal leaves D connected. -/
def DoubleTree (D : Finset V) : Prop :=
  D.Nonempty ∧ ∃ K ⊆ questions D, K.card + 1 = D.card ∧
    Connected D K ∧ Connected D (questions D \ K)

def cross (U M : Finset V) :=
  (questions (U ∪ M)).filter fun e => e.1 ∈ U ∧ e.2 ∈ M ∨ e.1 ∈ M ∧ e.2 ∈ U

noncomputable def levels (U M : Finset V) : V → ℝ :=
  fun x => if x ∈ U then 0 else if x ∈ M then 1 else 2

theorem diffs_mono {b n : ℕ} (h : b ≤ n) : diffs b ⊆ diffs n := by
  intro x hx
  obtain ⟨sub, size⟩ := mem_powersetCard.mp hx
  exact mem_powersetCard.mpr ⟨sub.trans (range_mono h), size⟩

theorem questions_mono {D E : Finset V} (h : D ⊆ E) : questions D ⊆ questions E := by
  intro e he
  obtain ⟨mem, ok⟩ := mem_filter.mp he
  exact mem_filter.mpr ⟨product_subset_product h h mem, ok⟩

theorem ends {D : Finset V} {e : Q} (h : e ∈ questions D) : e.1 ∈ D ∧ e.2 ∈ D :=
  mem_product.mp (mem_filter.mp h).1

end Reverse
