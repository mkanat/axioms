import Knowing.CellEnds

/-! # Counting selected subsets of minimal witnesses, with multiplicity -/

noncomputable section
namespace Knowing.Packing.Split
open Finset Inversions
open scoped Classical

variable {X I : Type} [Fintype X] [Fintype I] {n k l M B : ℕ}

def balls (n t : ℕ) : Finset (Finset (Fin n)) :=
  (range (t+1)).biUnion (fun i => powersetCard i univ)

theorem balls_le (n t : ℕ) :
    (balls n t).card ≤ ∑ i ∈ range (t+1), n.choose i := by
  refine card_biUnion_le.trans ?_
  simp [card_powersetCard]

theorem subsets_cost [DecidableEq X] {f : Finset X → Prop} (m : CellMap X n) (correct : m.realizes k f)
    (witness : I → Finset X) (size : ∀ p, (witness p).card = M)
    (yes : ∀ p, minimal f (witness p))
    (cap : ∀ R : Finset X, (univ.filter (fun p => R ⊆ witness p)).card * R.card.choose l ≤ B) :
    Fintype.card I * M.choose l ≤ (∑ i ∈ range (2*l+1), n.choose i) * B := by
  let all := univ.sigma fun p => powersetCard l (witness p)
  let piece (S : Finset (Fin n)) :=
    (univ.filter (fun p => m.reads S ⊆ witness p)).sigma fun _ => powersetCard l (m.reads S)
  have cover : all ⊆ (balls n (2*l)).biUnion piece := by
    rintro ⟨p,T⟩ h
    obtain ⟨small,eq⟩ := mem_powersetCard.mp (mem_sigma.mp h).2
    obtain ⟨S,bound,le,ge⟩ := m.endpoints correct (yes p) T small
    rw [eq] at bound
    exact mem_biUnion.mpr ⟨S,mem_biUnion.mpr ⟨S.card,mem_range_succ_iff.mpr bound,
      mem_powersetCard.mpr ⟨subset_univ _,rfl⟩⟩,mem_sigma.mpr
      ⟨mem_filter.mpr ⟨mem_univ _,ge⟩,mem_powersetCard.mpr ⟨le,eq⟩⟩⟩
  have total : all.card = Fintype.card I * M.choose l := by
    simp [all,card_sigma,card_powersetCard,size]
  rw [← total]
  refine (card_le_card cover).trans ((card_biUnion_le_card_mul _ _ B ?_).trans
    (Nat.mul_le_mul_right _ (balls_le ..)))
  intro S _
  simpa only [piece,card_sigma,card_powersetCard,sum_const,smul_eq_mul] using cap (m.reads S)

open Cslib.Circuits.Monotone.RealWPluck

def containsGraph (x : Finset (Cells l)) := ∃ p, hrGraph 2 l p ⊆ x

theorem minimal_graph (p : Vector l) : minimal containsGraph (hrGraph 2 l p) := by
  refine ⟨⟨p,Subset.rfl⟩,?_⟩
  rintro S h ⟨q,hq⟩
  refine eq_of_subset_of_card_le h ?_
  rw [hrGraph_card,← hrGraph_card 2 l q]
  exact card_le_card hq

set_option maxHeartbeats 600000 in
theorem endpoint_count (big : 10 ≤ l) (m : CellMap (Cells l) n)
    (correct : m.realizes k containsGraph) :
    (hrCol 2 l).choose l * (hrQ 2 l)^l ≤ ∑ i ∈ range (2*l+1), n.choose i := by
  have b := subsets_cost m correct (hrGraph 2 l) (hrGraph_card 2 l) (minimal_graph (l:=l))
    (l:=l) (B:=(hrQ 2 l)^l) (through_bound big)
  rw [Fintype.card_fun,Fintype.card_fin,Fintype.card_fin,hrD,two_mul,
    pow_add,mul_comm _ (Nat.choose ..),← mul_assoc] at b
  rw [two_mul]
  exact Nat.le_of_mul_le_mul_right b (pow_pos (hrQ_pos 2 l) l)

end Knowing.Packing.Split
