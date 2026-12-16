import Knowing.ChosenParity

/-!
# Extracting a dependence of d + 1 printed rows of d bits

The table records which original rows have been added into each
current row. A live row retains its own original index. No other live
row contains that index. This certifies nonemptiness of the relation.
-/

noncomputable section
namespace Knowing.XorRows
open Fast Batch Hash Finset
open scoped Classical symmDiff

abbrev Data (d : ℕ) := Fin (d+1) → Masks d
abbrev Work (d : ℕ) := Bits (d+1) × (Fin (d+1) → Bits (d+1))

variable {d : ℕ} (v : Data d)

def init (d : ℕ) : Work d := (univ,fun i => {i})

def pivots (s : Work d) (j : Fin d) :=
  s.1.filter (fun i => value v (s.2 i) j = true)

def remove (s : Work d) (j : Fin d) (p : Fin (d+1)) : Work d :=
  (s.1.erase p,fun i => if value v (s.2 i) j then s.2 i ∆ s.2 p else s.2 i)

def step (s : Work d) (j : Fin d) : Work d :=
  if h : (pivots v s j).Nonempty then remove v s j (first _ h) else s

def work : ℕ → Work d
  | 0 => init d
  | n+1 => if lt : n < d then step v (work n) ⟨n,lt⟩ else work n

def Good (s : Work d) (n : ℕ) :=
  d+1 ≤ s.1.card + n ∧
  (∀ i ∈ s.1, ∀ k ∈ s.1, k ∈ s.2 i ↔ k = i) ∧
  ∀ i ∈ s.1, ∀ j : Fin d, j.val < n → value v (s.2 i) j = false

theorem twice (a : Masks d) : a+a = 0 := by
  funext i
  change a i + a i = (0 : Bool)
  cases a i <;> rfl

theorem combine (a b : Bits (d+1)) : value v (a ∆ b) = value v a + value v b := by
  have eq : a ∆ b = (a ∪ b) \ (a ∩ b) := by
    ext i
    simp only [mem_symmDiff,mem_sdiff,mem_union,mem_inter]
    tauto
  have sub : a ∩ b ⊆ a ∪ b := inter_subset_left.trans subset_union_left
  unfold value
  rw [eq,← sum_union_inter,← sum_sdiff sub,add_assoc,twice,add_zero]

theorem update {s : Work d} {j : Fin d} (h : Good v s j.val) (p : Fin (d+1))
    (pivot : p ∈ pivots v s j) : Good v (remove v s j p) (j.val+1) := by
  obtain ⟨size,own,zero⟩ := h
  obtain ⟨mem,yes⟩ := mem_filter.mp pivot
  unfold Good remove
  dsimp only
  refine ⟨by rw [card_erase_of_mem mem]; omega,?_,?_⟩
  · intro i hi k hk
    obtain ⟨_,u⟩ := mem_erase.mp hi
    obtain ⟨ne,w⟩ := mem_erase.mp hk
    have no := mt (own _ mem k w).mp ne
    split <;> simp [mem_symmDiff,no,own i u k w]
  intro i hi k lt
  have u := (mem_erase.mp hi).2
  rcases Nat.lt_or_eq_of_le (Nat.le_of_lt_succ lt) with earlier|same
  · split
    · rw [combine,Pi.add_apply,zero i u k earlier,zero p mem k earlier]
      rfl
    exact zero i u k earlier
  obtain rfl := Fin.ext same
  split
  · next pos => rw [combine,Pi.add_apply,pos,yes]; rfl
  next no => exact Bool.eq_false_iff.mpr no

theorem maintains {s : Work d} {j : Fin d} (h : Good v s j.val) :
    Good v (step v s j) (j.val+1) := by
  unfold step
  split
  · next pos => exact update v h _ (picked _ pos)
  next no =>
    obtain ⟨size,own,zero⟩ := h
    refine ⟨by omega,own,fun i mem k lt => ?_⟩
    rcases Nat.lt_or_eq_of_le (Nat.le_of_lt_succ lt) with earlier|same
    · exact zero i mem k earlier
    obtain rfl := Fin.ext same
    exact Bool.eq_false_iff.mpr fun eq => no ⟨i,mem_filter.mpr ⟨mem,eq⟩⟩

theorem correct (n : ℕ) (le : n ≤ d) : Good v (work v n) n := by
  induction n with
  | zero => simp [Good,work,init]
  | succ n ih =>
    rw [work,dite_eq_left (show n < d from le)]
    exact maintains v (ih (by omega))

theorem remains : (work v d).1.Nonempty := by
  have := (correct v d le_rfl).1
  exact card_pos.mp (by omega)

def relation := (work v d).2 (first _ (remains v))

theorem dependent : (relation v).Nonempty ∧ value v (relation v) = 0 := by
  obtain ⟨_,own,zero⟩ := correct v d le_rfl
  have a := picked _ (remains v)
  exact ⟨⟨_,(own _ a _ a).mpr rfl⟩,funext fun k => zero _ a k k.isLt⟩

theorem total (w : Masks d) : parity (relation v) (fun i => v i ⬝ᵥ w) = false := by
  change (∑ i ∈ relation v, v i ⬝ᵥ w) = _
  rw [← sum_dotProduct]
  change value v (relation v) ⬝ᵥ w = _
  rw [(dependent v).2,zero_dotProduct]
  rfl

end Knowing.XorRows
