import Knowing.ProfileCollapse
import Knowing.NegativeGraphs

/-! # Many different compressed values on a negative batch without profile collisions -/

noncomputable section
namespace Knowing.GuardProfile
open Finset
open scoped Classical

open Blocks Fast Computability CliqueBits Batch ComplexityTheory View
open Cslib.BitString

variable {X B I Z : Type} [Fintype X] [Fintype I] {k d : ℕ}
    {A : Z → PairView X B I} {S : Finset Z}
    {q : Position I → Word} {f : Pack} {G : Z → CliqueInstance}

def presents (A : Z → PairView X B I) (G : Z → CliqueInstance)
    (S : Finset Z) (q : Position I → Word) (k : ℕ) :=
  ∀ z ∈ S, ∀ b (L : Finset I), L.card = k → Reading q b L (G z) ((A z b).profile k L)

def intact (f : Pack) (q : Position I → Word) := ∀ b L, ¬ collision f q b L

omit [Fintype X] in
theorem preserved (built : presents A G S q k) (hard : intact f q)
    {u v : Z} (hu : u ∈ S) (hv : v ∈ S) (eq : f (G u) = f (G v)) :
    ∀ m L, (A u m).profile k L ↔ (A v m).profile k L := by
  intro m L
  by_cases len : L.card = k
  · exact by_contra fun bad => hard m L
      ⟨G u,G v,_,_,built u hu m L len,built v hv m L len,eq,bad⟩
  exact iff_of_false (fun h => len h.1) (fun h => len h.1)

theorem count_words (good : Family A S k d) (built : presents A G S q k)
    (hard : intact f q) :
    S.card ≤ (S.image (f ∘ G)).card * (Fintype.card X).factorial :=
  good.count _ fun _ hu _ hv eq => preserved built hard hu hv eq

theorem full_count [LinearOrder X] (good : Family A S k d) (built : presents A G S q k)
    (rank : Finset I → ℕ)
    (sorted : ∀ z ∈ S, StrictMono (fun x => rank ((A z false).tag (.inl x))))
    (hard : intact f q) : (S.image (f ∘ G)).card = S.card :=
  card_image_of_injOn fun _ hu _ hv eq =>
    good.injective rank sorted hu hv (preserved built hard hu hv eq)

theorem require_long (good : Family A S k d) (built : presents A G S q k)
    (hard : intact f q) (blank : ∀ j, FormulaSAT.sat (q j) = false)
    (size : k ≤ Fintype.card I) (a : ℕ)
    (many : 2^(a+1) * (Fintype.card X).factorial ≤ S.card) :
    ∃ z ∈ S, G z ∉ cliqueLanguage ∧ a+1 ≤ (f (G z)).length := by
  obtain ⟨L,_,len⟩ := exists_subset_card_eq (show k ≤ (univ : Finset I).card by simpa)
  by_contra! short
  have all : S.image (f ∘ G) ⊆ shortWords a := by
    intro s hs
    obtain ⟨z,hz,rfl⟩ := mem_image.mp hs
    exact mem_shortWords.mpr (Nat.le_of_lt_succ (short z hz ((built _ hz false L len).no blank)))
  have few := lt_of_le_of_lt (card_le_card all) (card_shortWords_lt a)
  exact (not_lt_of_ge (many.trans (count_words good built hard)))
    (Nat.mul_lt_mul_of_pos_right few (Nat.factorial_pos _))

end Knowing.GuardProfile
