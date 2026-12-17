import Knowing.ProbeRank

/-! # Counting cuts with a bounded budget of marks -/

noncomputable section
namespace Knowing.Comparison
open Finset
open scoped Classical

variable {I A : Type} [LinearOrder I] {M : I → Finset A} {S : Finset I}
  {n k : ℕ} {ps : List ℕ}

def catalog (M : I → Finset A) (ps : List ℕ) (S : Finset I) :=
  ∀ i ∈ S, reads M (i ≤ ·) ps S

def smaller (M : I → Finset A) (S : Finset I) (n : ℕ) (a : A) (i : I) :=
  ∀ T ⊆ S, fixedBit M a T → rank M (i ≤ ·) n T

theorem ordered (small : ∀ i ∈ S, (M i).card ≤ k)
    (cuts : ∀ i ∈ S, rank M (i ≤ ·) n S) :
    S.card ≤ (4*k+1)^n := by
  induction n generalizing S with
  | zero =>
    rw [pow_zero]
    apply card_le_one.mpr
    intro i hi j hj
    exact le_antisymm ((cuts i hi i hi j hj).mp le_rfl) ((cuts j hj j hj i hi).mp le_rfl)
  | succ n ih =>
    by_cases ne : S.Nonempty
    swap
    · simp [not_nonempty_iff_eq_empty.mp ne]
    let l := S.min' ne
    let h := S.max' ne
    have left : l ∈ S := min'_mem _ _
    have right : h ∈ S := max'_mem _ _
    let V := M l ∪ M h
    let G (a) := S.filter (smaller M S n a)
    have part (a : A) (T : Finset I) (sub : T ⊆ G a) (bit : fixedBit M a T) :
        T.card ≤ (4*k+1)^n := by
      have incl : T ⊆ S := sub.trans (filter_subset ..)
      exact ih (fun i hi => small i (incl hi))
        (fun i hi => (mem_filter.mp (sub hi)).2 T incl bit)
    have bound (a) : (G a).card ≤ 2 * (4*k+1)^n := by
      let F := fun i => a ∈ M i
      have yes := part a _ (filter_subset F (G a))
        (fun _ hx _ hy => iff_of_true (mem_filter.mp hx).2 (mem_filter.mp hy).2)
      have no := part a _ (filter_subset (fun i => ¬F i) (G a))
        (fun _ hx _ hy => iff_of_false (mem_filter.mp hx).2 (mem_filter.mp hy).2)
      rw [two_mul,← card_filter_add_card_filter_not F]
      exact Nat.add_le_add yes no
    have cover : S ⊆ insert l (V.biUnion G) := by
      intro i hi
      by_cases e : i = l
      · exact mem_insert.mpr (.inl e)
      have diff : ¬ (i ≤ l ↔ i ≤ h) := fun eq =>
        e (le_antisymm (eq.mpr (le_max' S i hi)) (min'_le S i hi))
      obtain ⟨a,ha,red⟩ := cuts i hi l left h right diff
      exact mem_insert.mpr (.inr (mem_biUnion.mpr ⟨a,ha,mem_filter.mpr ⟨hi,red⟩⟩))
    have few : V.card ≤ k+k := (card_union_le ..).trans
      (Nat.add_le_add (small l left) (small h right))
    have total : (V.biUnion G).card ≤ 4*k*(4*k+1)^n := by
      apply card_biUnion_le.trans
      apply (sum_le_sum (s:=V) fun a _ => bound a).trans
      rw [sum_const,smul_eq_mul]
      exact (Nat.mul_le_mul_right _ few).trans (le_of_eq (by ring))
    have one : 1 ≤ (4*k+1)^n := Nat.one_le_pow _ _ (by omega)
    apply (card_le_card cover).trans
    refine (card_insert_le ..).trans ?_
    rw [pow_succ',add_mul,one_mul]
    exact Nat.add_le_add total one

theorem catalog.upper (all : catalog M ps S) (small : ∀ i ∈ S, (M i).card ≤ k) :
    S.card ≤ (4*k+1)^score ps :=
  ordered small fun i hi => (all i hi).rank_bound

end Knowing.Comparison
