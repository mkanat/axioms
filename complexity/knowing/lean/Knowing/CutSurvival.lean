import Knowing.CutFilter

/-! # Every realizable threshold survives the list algorithm -/

noncomputable section
namespace Knowing.Comparison
open Finset
open scoped Classical

variable {A I : Type} [LinearOrder I] {S : Finset I} {i : I} {ps : List ℕ}
  {k n : ℕ} {T : Finset A} {P : I → Program A}

theorem wrong_mark {Y K : Finset A} (known : Y = K ∩ T)
    (correct : ∀ j ∈ S, ((P j).out T = true ↔ j ≤ i))
    {j : I} (bad : j ∈ mistakes (fun z => (P z).out Y) S i) :
    ∃ a ∈ T, a ∈ uses P K Y j := by
  subst Y
  obtain ⟨mem,diff⟩ := mem_filter.mp bad
  apply (P j).missed inter_subset_right (Subset.refl _)
  exact fun eq => diff (by simpa only [eq] using correct j mem)

theorem put_inter (a : A) (K T : Finset A) :
    Program.put a (decide (a ∈ T)) (K ∩ T) = insert a K ∩ T := by
  ext x
  by_cases e : a ∈ T
  · by_cases eq : x = a <;> simp [Program.put,e,eq]
  by_cases eq : x = a <;> simp [Program.put,e,eq]

theorem survives (small : T.card ≤ k) (mem : i ∈ S)
    (correct : ∀ j ∈ S, ((P j).out T = true ↔ j ≤ i)) (K : Finset A)
    (bound : ∀ j ∈ S, (P j).steps n K (K ∩ T)) :
    i ∈ sieve P k n S K (K ∩ T) := by
  induction n generalizing S K with
  | zero =>
    rw [sieve]
    apply mem_filter.mpr
    refine ⟨mem,le_of_eq (card_eq_zero.mpr (eq_empty_of_forall_notMem ?_))⟩
    intro j bad
    obtain ⟨a,_,ha⟩ := wrong_mark rfl correct bad
    exact (mem_sdiff.mp ha).2 (bound j (mem_filter.mp bad).1 (mem_sdiff.mp ha).1)
  | succ n ih =>
    let Y := K ∩ T
    let branch (a : A) (b : Bool) :=
      sieve P k n (group P S K Y a) (insert a K) (Program.put a b Y)
    let W := S.filter fun j => ∀ a ∈ uses P K Y j, ∃ b, j ∈ branch a b
    have part : W ⊆ S := filter_subset ..
    have pass : i ∈ W := by
      refine mem_filter.mpr ⟨mem,fun a ha => ⟨decide (a ∈ T),?_⟩⟩
      unfold branch Y
      rw [put_inter]
      refine ih (mem_filter.mpr ⟨mem,ha⟩) (fun j hj => correct _ (mem_filter.mp hj).1) _ ?_
      intro j hj
      rw [← put_inter]
      exact bound j (mem_filter.mp hj).1 a (mem_filter.mp hj).2 _
    let E := mistakes (fun z => (P z).out Y) W i
    let both (a) := branch a false ∪ branch a true
    have cover : E ⊆ T.biUnion both := by
      intro j bad
      have yes : j ∈ W := (mem_filter.mp bad).1
      obtain ⟨a,ha,inpath⟩ := wrong_mark rfl (fun z hz => correct z (part hz)) bad
      obtain ⟨b,hb⟩ := (mem_filter.mp yes).2 a inpath
      refine mem_biUnion.mpr ⟨a,ha,?_⟩
      cases b
      · exact mem_union_left _ hb
      exact mem_union_right _ hb
    have few (a) : (both a).card ≤ 2 * cap k n := by
      rw [two_mul]
      exact (card_union_le ..).trans (Nat.add_le_add (sieve_bound ..) (sieve_bound ..))
    rw [sieve]
    refine mem_filter.mpr ⟨pass, (card_le_card cover).trans (card_biUnion_le.trans ?_)⟩
    apply (sum_le_sum (s:=T) (fun a _ => few a)).trans
    rw [sum_const,smul_eq_mul]
    exact Nat.mul_le_mul_right _ small

theorem all_cuts (ok : ∀ j ∈ S, (P j).fits ps) (k : ℕ) :
    let W := sieve P k (score ps) S ∅ ∅
    W ⊆ S ∧ W.card ≤ cap k (score ps) ∧
      ∀ i ∈ S, ∀ T : Finset A, T.card ≤ k →
        (∀ j ∈ S, ((P j).out T = true ↔ j ≤ i)) → i ∈ W := by
  refine ⟨sieve_subset ..,sieve_bound ..,fun i hi T small correct => ?_⟩
  simpa using survives small hi correct ∅
    (fun j hj => (ok j hj).steps_bound ∅ (∅ ∩ T))

end Knowing.Comparison
