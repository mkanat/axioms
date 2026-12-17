import Knowing.DownStep
import Knowing.CutLocate

/-! # Listing possible transitions by finding one further mark -/

noncomputable section
namespace Knowing.Comparison
open Finset
open scoped Classical

variable {A : Type} {P : ℕ → Program A} {T Y : Finset A} {h x k : ℕ} {ps : List ℕ}

def grow (P : ℕ → Program A) (h : ℕ) : ℕ → Finset A → Finset ℕ
  | 0,Y => {spot P Y h}
  | k+1,Y => insert (spot P Y h) ((watch P Y h).biUnion fun a => grow P h k (insert a Y))

theorem grow_size (ok : ∀ j < 2^h, (P j).fits ps) (k : ℕ) (Y : Finset A) :
    (grow P h k Y).card ≤ (2*ps.sum+1)^k := by
  induction k generalizing Y with
  | zero => simp [grow]
  | succ k ih =>
    rw [grow,pow_succ',add_mul,one_mul]
    refine (card_insert_le ..).trans (Nat.add_le_add ?_ (Nat.one_le_pow _ _ (by omega)))
    apply card_biUnion_le.trans
    apply (sum_le_sum (s:=watch P Y h) (fun a _ => ih (insert a Y))).trans
    rw [sum_const,smul_eq_mul]
    exact Nat.mul_le_mul_right _ (watch_size ok Y)

theorem grow_complete (bound : x < 2^h)
    (answers : ∀ j < 2^h, ((P j).out T = true ↔ j ≤ x))
    (part : Y ⊆ T) (left : T.card ≤ k + Y.card) : x ∈ grow P h k Y := by
  induction k generalizing Y with
  | zero =>
    apply mem_singleton.mpr
    by_contra ne
    obtain ⟨a,mem,yes⟩ := hidden_mark bound answers part ne
    have sub := insert_subset yes part
    have size := card_le_card sub
    rw [card_insert_of_notMem (mem_sdiff.mp mem).2] at size
    omega
  | succ k ih =>
    rw [grow]
    by_cases e : x = spot P Y h
    · exact mem_insert.mpr (.inl e)
    obtain ⟨a,mem,yes⟩ := hidden_mark bound answers part e
    refine mem_insert.mpr (.inr (mem_biUnion.mpr ⟨a,mem,ih (insert_subset yes part) ?_⟩))
    rw [card_insert_of_notMem (mem_sdiff.mp mem).2]
    omega

theorem two_lists (ok : ∀ j < 2^h, (P j).fits ps) (k : ℕ) :
    let W := locate ps k h P ∩ grow P h k ∅
    W.card ≤ min ((4*k+1)^score ps) ((2*ps.sum+1)^k) ∧
      ∀ x < 2^h, ∀ T : Finset A, T.card ≤ k →
        (∀ j < 2^h, ((P j).out T = true ↔ j ≤ x)) → x ∈ W := by
  refine ⟨le_min ((card_le_card inter_subset_left).trans (locate_bound ..))
    ((card_le_card inter_subset_right).trans (grow_size ok _ _)),?_⟩
  exact fun x lt T small answers =>
    mem_inter.mpr ⟨locate_complete ok small lt answers,
      grow_complete lt answers (empty_subset T) (by simpa using small)⟩

end Knowing.Comparison
