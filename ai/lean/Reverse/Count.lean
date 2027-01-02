import Reverse.Trees
import Reverse.Support

/-! A forced target can be omitted from the question menu without losing
connectivity. This bounds the number of simultaneous targets, regardless of
their values and independently of uniqueness. -/

namespace Reverse
open Finset Inference Inference.Individual

theorem card_diffs (n : ℕ) : (diffs n).card = n.choose 2 := by
  simp [diffs,differences]

private theorem clique_size (D : Finset V) (a : ℕ) (ha : ∀ v ∈ D, a ∈ v) :
    (questions D).card = D.card.choose 2 := by
  rw [← card_powersetCard]
  apply card_bij (fun e _ => ({e.1,e.2} : Finset V))
  · intro e he
    have h := Reverse.ends he
    have ne : e.1 ≠ e.2 := by
      intro eq
      exact (mem_filter.mp he).2.1.ne (congrArg (fun x : V => x.sort (· ≤ ·)) eq)
    exact mem_powersetCard.mpr ⟨insert_subset h.1 (singleton_subset_iff.mpr h.2),card_pair ne⟩
  · rintro ⟨x,y⟩ hx ⟨u,v⟩ hu eq
    have lt : x.sort (· ≤ ·) < y.sort (· ≤ ·) := (mem_filter.mp hx).2.1
    have lt' : u.sort (· ≤ ·) < v.sort (· ≤ ·) := (mem_filter.mp hu).2.1
    have xy : x = u ∨ x = v := by
      have h : x ∈ ({u,v} : Finset V) := eq ▸ mem_insert_self _ _
      simpa using h
    have vu : v = x ∨ v = y := by
      have h : v ∈ ({x,y} : Finset V) := eq.symm ▸ mem_insert_of_mem (mem_singleton_self v)
      simpa using h
    have uy : u = x ∨ u = y := by
      have h : u ∈ ({x,y} : Finset V) := eq.symm ▸ mem_insert_self _ _
      simpa using h
    grind
  · intro pair hp
    obtain ⟨sub,size⟩ := mem_powersetCard.mp hp
    obtain ⟨x,y,ne,rfl⟩ := card_eq_two.mp size
    have hx := sub (mem_insert_self _ _)
    have hy := sub (mem_insert_of_mem (mem_singleton_self y))
    obtain ⟨e,he,h⟩ := oriented hx hy ne (not_disjoint_iff.mpr ⟨a,ha _ hx,ha _ hy⟩)
    exact ⟨e,he,by rcases h with rfl | rfl; rfl; exact pair_comm ..⟩

theorem card_questions (n : ℕ) : (questions (diffs n)).card = n * (n-1).choose 2 := by
  let Qs := fun a => questions (starAt (range n) a)
  have cover : questions (diffs n) = (range n).biUnion Qs := by
    ext e
    constructor
    · intro he
      have h := Reverse.ends he
      obtain ⟨a,ha,hb⟩ := not_disjoint_iff.mp (mem_filter.mp he).2.2
      exact mem_biUnion.mpr ⟨a,(mem_powersetCard.mp h.1).1 ha,mem_filter.mpr
        ⟨mem_product.mpr ⟨mem_filter.mpr ⟨h.1,ha⟩,mem_filter.mpr ⟨h.2,hb⟩⟩,
        (mem_filter.mp he).2⟩⟩
    · intro he
      obtain ⟨_,_,h⟩ := mem_biUnion.mp he
      exact questions_mono (filter_subset _ _) h
  have unique : (↑(range n) : Set ℕ).PairwiseDisjoint Qs := by
    intro a _ b _ ne
    apply disjoint_left.mpr
    intro e ea eb
    have eq (x : V) (ha : x ∈ starAt (range n) a) (hb : x ∈ starAt (range n) b) :
        ({a,b} : V) = x :=
      eq_of_subset_of_card_le (insert_subset (mem_filter.mp ha).2
        (singleton_subset_iff.mpr (mem_filter.mp hb).2)) (by
          rw [card_pair ne,(mem_powersetCard.mp (mem_filter.mp ha).1).2])
    have h := Reverse.ends ea
    have h' := Reverse.ends eb
    exact (mem_filter.mp ea).2.1.ne (congrArg (fun x : V => x.sort (· ≤ ·))
      ((eq _ h.1 h'.1).symm.trans (eq _ h.2 h'.2)))
  rw [cover,card_biUnion unique]
  have h (a : ℕ) (ha : a ∈ range n) : (Qs a).card = (n-1).choose 2 := by
    dsimp only [Qs]
    rw [clique_size (starAt (range n) a) a (fun _ hx => (mem_filter.mp hx).2),
      star_size _ _ ha,card_range]
  rw [sum_congr rfl h]
  simp

theorem capacity_eq {n : ℕ} (hn : 3 ≤ n) :
    capacity n + (diffs n).card = (questions (diffs n)).card + 1 := by
  rw [capacity,card_diffs,card_questions]
  have h := Nat.choose_mul_succ_eq (n-1) 2
  rw [Nat.sub_add_cancel (by omega : 1 ≤ n), mul_comm, mul_comm (n.choose 2),
    show n-2 = n-3+1 by omega,add_mul,one_mul] at h
  omega

theorem questions_connected (n : ℕ) : Connected (diffs n) (questions (diffs n)) := by
  intro S h
  apply Individual.connected (range n) S
  intro e he a b j ha le
  have hab : (a ∈ diffs n ∧ b ∈ diffs n) ∧ a ≠ b ∧ ¬ Disjoint a b := by
    obtain ⟨x,_,ha,hb,ne⟩ := (Individual.legal _).mp he
    have ends := Individual.ends _ _ he
    have touch := not_disjoint_iff.mpr
      ⟨x,(mem_filter.mp ha).2,(mem_filter.mp hb).2⟩
    rcases j with rfl | rfl
    · exact ⟨ends,ne,touch⟩
    · exact ⟨ends.symm,ne.symm,fun h => touch h.symm⟩
  obtain ⟨f,hf,joins⟩ := oriented hab.1.1 hab.1.2 hab.2.1 hab.2.2
  exact h f hf a b joins ha le

/-- Whatever their answers, the remaining questions must still connect
all differences. No subset of those questions can force more targets. -/
theorem target_bound {n : ℕ} {r s : V → ℝ} {T K : Finset Q}
    (sub : T ⊆ questions (diffs n)) (recn : RankReconstructs n r s T K) :
    T.card ≤ capacity n := by
  have h : Describes s (questions (diffs n) \ T) (questions (diffs n)) := by
    intro e he t ht
    by_cases h : e ∈ T
    · exact recn.2.2 _ h t (fun f hf => ht f (recn.1 hf))
    · exact ht e (mem_sdiff.mpr ⟨he,h⟩)
  have lower := minimum_lower (questions_connected n) h
  have size := card_sdiff_add_card_eq_card sub
  by_cases hn : 3 ≤ n
  · have := capacity_eq hn
    omega
  have small : n = 0 ∨ n = 1 ∨ n = 2 := by omega
  have le := card_le_card sub
  rw [card_questions] at le
  refine le.trans ?_
  rcases small with rfl | rfl | rfl <;> decide

theorem possible_le {n k : ℕ} (p : RankPossible n k) : k ≤ capacity n := by
  obtain ⟨_,_,_,sub,rfl,h⟩ := p
  exact target_bound sub h.1

theorem capacity_mono : Monotone capacity := by
  intro a b le
  exact Nat.add_le_add_right (Nat.mul_le_mul (Nat.sub_le_sub_right le 3)
    (Nat.choose_le_choose 2 le)) _

/-- The first universe size that can fit k simultaneous targets, for k ≥ 2. -/
def minimumEntities (k : ℕ) : ℕ :=
  Nat.find (show ∃ n, k ≤ capacity n from by
    have bound := Nat.le_mul_of_pos_right k (Nat.choose_pos (by omega : 2 ≤ k + 3))
    exact ⟨k+3,by simp [capacity]; omega⟩)

theorem minimum_spec (k : ℕ) : k ≤ capacity (minimumEntities k) :=
  Nat.find_spec (p := fun n => k ≤ capacity n) _

theorem minimum_le_iff {k n : ℕ} : minimumEntities k ≤ n ↔ k ≤ capacity n := by
  refine ⟨fun le => (minimum_spec k).trans (capacity_mono le),fun h => ?_⟩
  exact Nat.find_min' _ h

theorem minimum_four {k : ℕ} (lo : 2 ≤ k) : 4 ≤ minimumEntities k := by
  by_contra! h
  have h' : k ≤ capacity 3 := minimum_le_iff.mp (by omega)
  rw [show capacity 3 = 1 by decide] at h'
  omega

theorem below_minimum {k : ℕ} (lo : 2 ≤ k) : capacity (minimumEntities k - 1) < k := by
  have := minimum_four lo
  exact Nat.lt_of_not_ge fun h => by
    have h' := minimum_le_iff.mpr h
    omega

end Reverse
