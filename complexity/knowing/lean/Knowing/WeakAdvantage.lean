import Knowing.NarrowDomination
import Knowing.RealWiring

/-! # Bounding the advantage at every threshold by a quantity linear in size -/

noncomputable section
namespace Knowing.Packing.Local
open Knowing.Packing.Smaller
open Finset
open scoped Classical

open Cslib.Combinatorics.BernoulliSubset
variable {X I Ω : Type} [DecidableEq X] [Fintype X] [Fintype I]
    {D Q t k s : ℕ} {P : I → Finset X} {f : Value X} {g u : Test X}
    {E : Finset I} {N : Test X} {base : Set (Ω → ℝ)}

omit [DecidableEq X] in
theorem change_gap (live : 0 < Fintype.card I) (ok : tracks P E N u g)
    (bE : 2^t*E.card ≤ 2*s*Fintype.card I)
    (bN : (2:ℝ)^t * bernProb univ (1/4) N ≤ s) :
    (2:ℝ)^t * ((accepts P u).card / (Fintype.card I:ℝ) - bernProb univ (1/4) u) ≤
      3*s + (2:ℝ)^t * ((accepts P g).card / (Fintype.card I:ℝ) - bernProb univ (1/4) g) := by
  have sub : accepts P u ⊆ E ∪ accepts P g := by
    intro i hi
    by_cases bad : i ∈ E
    · exact mem_union_left _ bad
    exact mem_union_right _ (mem_filter.mpr ⟨mem_univ _,ok.1 i bad (mem_filter.mp hi).2⟩)
  have y : (2:ℝ)^t*((accepts P u).card / (Fintype.card I:ℝ)) ≤
      2*s+(2:ℝ)^t*((accepts P g).card / (Fintype.card I:ℝ)) := by
    have cast : (0:ℝ) < Fintype.card I := by exact_mod_cast live
    rw [← mul_div_assoc,← mul_div_assoc,div_le_iff₀ cast,add_mul,div_mul_cancel₀ _ cast.ne']
    have le := Nat.mul_le_mul_left (2^t) ((card_le_card sub).trans (card_union_le ..))
    rw [mul_add] at le
    exact_mod_cast le.trans (Nat.add_le_add bE le_rfl)
  have h : bernProb univ (1/4) g ≤ bernProb univ (1/4) N + bernProb univ (1/4) u := by
    apply le_trans _ (bernProb_or_le univ (by norm_num : 0 ≤ (1:ℝ)/4) (by norm_num) N u)
    exact bernProb_mono (by norm_num) (by norm_num)
      fun Y _ m => or_iff_not_imp_left.mpr (fun n => ok.2 Y n m)
  linarith only [y,bN,mul_le_mul_of_nonneg_left h (by positivity : 0 ≤ (2:ℝ)^t)]

theorem weak (c : Plan P Q D k t) (last : Final c)
    (live : 0 < Fintype.card I) (r : Finset X → Ω) (init : ∀ a ∈ base, thin t (a ∘ r))
    {v : Signal Ω} (run : computes k base s v) :
    (2:ℝ)^t * ((accepts P (v ∘ r)).card / (Fintype.card I:ℝ) -
      bernProb univ (1/4) (v ∘ r)) ≤ 3*s+1 := by
  obtain ⟨E,N,g,τ,bE,bN,hg,ok⟩ := threshold_track c r init run
  apply (change_gap live ok bE bN).trans
  have d := dominate c last live hg τ
  exact add_le_add le_rfl ((mul_le_mul_of_nonneg_left (by linarith only [d]) (by positivity)).trans
    c.error_one)

open Cslib.Circuits.Monotone.RealWPluck

theorem weak_table {l : ℕ} (big : 10 ≤ l) (tp : 0 < t) (h : Capacity l k t)
    (C : MonotoneRealCircuit k (hrN 2 l) s) (τ : ℝ) :
    (2:ℝ)^t * ((positive l).ev (fun x => ind (τ ≤ C.eval x)) -
      (noise l).ev (fun x => ind (τ ≤ C.eval x))) ≤ 3*s+1 := by
  obtain ⟨c,last⟩ := calibrated big tp h
  have live : 0 < Fintype.card (Vector l) := by
    rw [Fintype.card_fun,Fintype.card_fin,Fintype.card_fin]
    exact pow_pos (hrQ_pos 2 l) _
  rw [uniform_table l (fun x => τ ≤ C.eval x)]
  exact weak c last live (padToN (hrN 2 l)) (terminal_width tp) (interpret C τ)

end Knowing.Packing.Local
