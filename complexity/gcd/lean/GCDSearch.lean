import GCDCompatibility
open ReasonGCD.Compatibility
namespace ReasonGCD.Search

/-- One symbol for an elementary question with an answer, a Change
target, the start of a creation or the end of a placement. -/
def alphabet (s : ℕ) := 6*s^3 + s + 2

-- One token per question with its read or prescribed answer.
-- A placement also has a start (create or change a named role) and an end.
theorem length_bound (r f c u R F C : ℕ) (hr : r ≤ R) (hf : f ≤ F)
    (hc : c ≤ C) (hu : u ≤ f) :
    r+f+2*(c+u) ≤ R+3*F+2*C ∧ R+3*F+2*C ≤ 3*(R+F+C) := by omega

theorem unbounded_reads (b s f c u : ℕ) (hu : u ≤ f) (hb : f+c ≤ b)
    (blocks : List ℕ) (n : blocks.length ≤ b+1) (h : ∀ j ∈ blocks, j ≤ 2*s^3) :
    blocks.sum + f + 2*(c+u) ≤ (b+1)*(2*s^3)+3*b := by
  have le := horizon_bound b s blocks n h
  unfold horizon at le
  rw [Nat.mul_add, Nat.mul_one] at le
  omega

abbrev Short (k l : ℕ) := Σ n : Fin (l+1), Fin n.val → Fin k

theorem number (k l : ℕ) : Fintype.card (Short k l) = ∑ i ∈ Finset.range (l+1), k^i := by
  rw [← Fin.sum_univ_eq_sum_range]
  simp [Short, Fintype.card_sigma]

theorem geometric (k l : ℕ) (hk : 2 ≤ k) :
    (∑ i ∈ Finset.range (l+1), k^i) ≤ 2*k^l := by
  induction l with
  | zero => simp
  | succ l ih =>
    rw [Finset.sum_range_succ]
    have h : 2*k^l ≤ k^(l+1) := by rw [pow_succ, Nat.mul_comm 2]; gcongr
    omega

/-- Count all possible logs, including those that no solver can realize. -/
theorem logs (s l : ℕ) :
    Fintype.card (Short (alphabet s) l) ≤ 2*(alphabet s)^l := by
  rw [number]
  exact geometric _ _ (by unfold alphabet; omega)

theorem calls {P : Type} [Fintype P] {s l : ℕ} (log : P → Short (alphabet s) l)
    (distinct : Function.Injective log) :
    Fintype.card P ≤ 2*(alphabet s)^l := by
  exact (Fintype.card_le_of_injective log distinct).trans (logs s l)

-- Store the subset of a read block and its answers in a four-valued table.
theorem tables (q : ℕ) : Fintype.card (Fin q → Option (Fin 3)) = 4^q := by
  simp

abbrev Key (s b : ℕ) :=
  Short (alphabet s) (3*b) × (Fin (b+1) → Fin (2*s^3) → Option (Fin 3))

theorem cached {P : Type} [Fintype P] {s b : ℕ} (code : P → Key s b)
    (distinct : Function.Injective code) :
    Fintype.card P ≤ 2*(alphabet s)^(3*b) * 4^(2*s^3*(b+1)) := by
  apply (Fintype.card_le_of_injective code distinct).trans
  rw [Fintype.card_prod, number, Fintype.card_fun, tables, Fintype.card_fin, pow_mul 4 (2*s^3) (b+1)]
  exact Nat.mul_le_mul_right _ (geometric (alphabet s) (3*b) (by unfold alphabet; omega))

-- Filtering by answers commutes within one unchanged configuration.
theorem commute {W : Type} (s : Set W) (q t : W → Fin 3) (a b : Fin 3) :
    {w | (w ∈ s ∧ q w = a) ∧ t w = b} = {w | (w ∈ s ∧ t w = b) ∧ q w = a} := by
  ext w; simp only [Set.mem_ofPred_eq]; tauto

theorem keys (s b : ℕ) :
    Fintype.card (Key s b) ≤ 2*(alphabet s)^(3*b) * 4^(2*s^3*(b+1)) :=
  cached (s := s) (b := b) id Function.injective_id

/-- A whole block of reads filters by the set of question-answer pairs.
The length also agrees after duplicates have been removed. -/
def restrictBlock {W : Type} (S : Set W) (queries : ℕ → W → Fin 3)
    (block : List (ℕ × Fin 3)) : Set W :=
  {w ∈ S | ∀ e ∈ block, queries e.1 w = e.2}

theorem same_block {W : Type} (S : Set W) (queries : ℕ → W → Fin 3)
    {a b : List (ℕ × Fin 3)} (perm : a.Perm b) :
    restrictBlock S queries a = restrictBlock S queries b ∧ a.length = b.length := by
  refine ⟨?_,perm.length_eq⟩
  ext w
  simp only [restrictBlock,Set.mem_ofPred_eq,perm.mem_iff]

end ReasonGCD.Search
