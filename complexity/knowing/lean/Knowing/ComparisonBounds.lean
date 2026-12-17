import Knowing.FewMarks
import Knowing.OrStairs

/-! # Bounds in both directions for each batch schedule -/

noncomputable section
namespace Knowing.Comparison
open Finset
open scoped Classical

variable {A I : Type} {M : I → Finset A} {f : I → Prop} {ps : List ℕ}
    {q n k : ℕ} {S : Finset I}

theorem nonstop {U : Finset A} (fewer : U.card ≤ ps.sum)
    (suff : ∀ T ⊆ S, agrees M U T → constantOn f T) : reads M f ps S := by
  induction ps generalizing S U with
  | nil =>
    have z : U = ∅ := card_eq_zero.mp (by simpa using fewer)
    exact suff S (Subset.refl _) (by simp [agrees,z])
  | cons p ps ih =>
    obtain ⟨V,sub,card⟩ := exists_subset_card_eq (min_le_right p U.card)
    refine ⟨V,card.le.trans (min_le_left ..),fun T inc same => ih (U:=U \ V) ?_ ?_⟩
    · rw [card_sdiff_of_subset sub,card]
      rw [List.sum_cons] at fewer
      omega
    intro R inside agree
    apply suff _ (inside.trans inc)
    intro a ha
    by_cases hv : a ∈ V
    · exact (same a hv).mono inside
    exact agree a (mem_sdiff.mpr ⟨ha,hv⟩)

theorem parallel_schedule (h : reads M f [ps.sum] S) : reads M f ps S := by
  obtain ⟨U,cap,rest⟩ := h
  exact nonstop cap rest

theorem binomial (ps : List ℕ) (k : ℕ) :
    ∃ M : ℕ → Names, (∀ i < (ps.sum+k).choose ps.sum, (M i).card ≤ k) ∧
      catalog M ps (range ((ps.sum+k).choose ps.sum)) := by
  let r := Stair.build ps.sum k
  exact ⟨r.col,r.size,fun i hi => parallel_schedule (r.parallel i hi)⟩

theorem extend {M : ℕ → Finset A} (c : catalog M ps (range n)) :
    ∃ P : ℕ → Program A, (∀ j, (P j).fits ps) ∧
      ∀ j, ∀ i < n, ((P j).out (M i) = true ↔ j ≤ i) := by
  have test (j : ℕ) : reads M (j ≤ ·) ps (range n) := by
    by_cases lt : j < n
    · exact c _ (mem_range.mpr lt)
    apply nonstop (U:=∅) (by simp)
    intro T sub _ x hx y hy
    have a := mem_range.mp (sub hx)
    have b := mem_range.mp (sub hy)
    omega
  choose P ok spec using fun j => compile (test j)
  exact ⟨P,ok,fun j i hi => spec j i (mem_range.mpr hi)⟩

theorem upper {M : ℕ → Finset A} (c : catalog M ps (range n))
    (small : ∀ i < n, (M i).card ≤ k) :
    n ≤ min ((4*k+1)^score ps) ((2*ps.sum+1)^k) := by
  obtain ⟨P,ok,spec⟩ := extend c
  obtain ⟨bound,all⟩ := two_lists (P:=P) (h:=n) (fun i _ => ok i) k
  rw [← card_range n]
  apply (card_le_card _).trans bound
  intro i hi
  have lt := mem_range.mp hi
  exact all i (lt.trans (Nat.lt_two_pow_self)) (M i) (small i lt) fun j _ => spec j i lt

theorem singles (q : ℕ) : score (List.replicate q 1) + 1 = 2^q := by
  rw [score_prod,List.map_replicate,List.prod_replicate]

theorem single_batch (q : ℕ) : score [q] = q := by simp [score]

end Knowing.Comparison
