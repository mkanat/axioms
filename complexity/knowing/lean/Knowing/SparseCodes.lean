import Knowing.ProbeFamilies

/-! # The number of sparse messages encodable by a list of questions -/

noncomputable section
namespace Knowing.Probes
open Blocks Fast Finset
open scoped Classical

open Patterns Computability ComplexityTheory

def volume (q k : ℕ) := (small (range q) k).card

theorem upper (q k : ℕ) : volume q k ≤ (q+k).choose k := by
  simpa [volume] using count_small (range q) k

theorem both (q k : ℕ) : (q+k).choose k ≤ volume q k * volume k q := by
  let U := ((range q).disjSum (range k)).powersetCard k
  have size : U.card = (q+k).choose k := by simp [U]
  rw [← size,volume,volume,← card_product]
  apply card_le_card_of_injOn (fun u => (u.toLeft,range k \ u.toRight))
  · intro u hu
    obtain ⟨sub,sz⟩ := mem_powersetCard.mp hu
    obtain ⟨le,ri⟩ := subset_disjSum.mp sub
    refine mem_product.mpr ⟨mem_small.mpr ⟨le,card_toLeft_le.trans_eq sz⟩,
      mem_small.mpr ⟨sdiff_subset,?_⟩⟩
    rw [card_sdiff_of_subset ri,card_range]
    have a := card_le_card le
    rw [card_range] at a
    have b : u.toLeft.card + u.toRight.card = k := card_toLeft_add_card_toRight.trans sz
    omega
  · intro u hu v hv e
    obtain ⟨left,right⟩ := Prod.mk.inj e
    have su := (subset_disjSum.mp (mem_powersetCard.mp hu).1).2
    have sv := (subset_disjSum.mp (mem_powersetCard.mp hv).1).2
    have r : u.toRight = v.toRight := by
      ext j
      have iff := Finset.ext_iff.mp right j
      simp only [mem_sdiff] at iff
      exact ⟨fun h => Classical.byContradiction fun hn => (iff.mpr ⟨su h,hn⟩).2 h,
        fun h => Classical.byContradiction fun hn => (iff.mp ⟨sv h,hn⟩).2 h⟩
    exact eq_disjSum_iff.mpr ⟨left,r⟩ |>.trans toLeft_disjSum_toRight

theorem halve (q k : ℕ) : volume q k ≤ volume q ((k+1)/2) ^ 2 := by
  let r := (k+1)/2
  let U := small (range q) r
  rw [sq]
  change (small (range q) k).card ≤ U.card * U.card
  rw [← card_product]
  refine le_trans (card_le_card (t:=(U ×ˢ U).image fun u => u.1 ∪ u.2) ?_) card_image_le
  intro t ht
  obtain ⟨sub,sz⟩ := mem_small.mp ht
  obtain ⟨s,st,z⟩ := exists_subset_card_eq (min_le_left t.card r)
  refine mem_image.mpr ⟨(s,t \ s),mem_product.mpr
    ⟨mem_small.mpr ⟨st.trans sub,z.le.trans (min_le_right _ _)⟩,
      mem_small.mpr ⟨sdiff_subset.trans sub,?_⟩⟩,?_⟩
  · rw [card_sdiff_of_subset st,z]
    unfold r
    omega
  · exact union_sdiff_of_subset st

theorem volume_max {q k : ℕ} (le : k ≤ q) : volume k q ≤ volume q k := by
  apply card_le_card
  intro t ht
  have sub := (mem_small.mp ht).1
  exact mem_small.mpr ⟨sub.trans (range_mono le),(card_le_card sub).trans_eq (card_range _)⟩

theorem fourth {q k : ℕ} (le : k ≤ q) :
    (q+k).choose k ≤ volume q ((k+1)/2) ^ 4 := by
  have b := halve q k
  exact (both q k).trans ((Nat.mul_le_mul b ((volume_max le).trans b)).trans_eq (by ring))

theorem poly_iff {q k : ℕ → ℕ} (le : ∀ n, k n ≤ q n) :
    Sized unary (binomial q k) ↔ Sized unary (fun n => volume (q n) (k n)) := by
  refine ⟨fun h => h.le (fun _ => upper ..),fun h => (h.pow 2).le (fun n => ?_)⟩
  rw [sq]
  exact (both (q n) (k n)).trans (Nat.mul_le_mul_left _ (volume_max (le n)))

theorem sat_volume_iff {q k : ℕ → ℕ} (hq : E unary q) (hk : E unary k)
    (le : ∀ n, k n ≤ q n) (few : Sized unary fun n => volume (q n) (k n)) :
    Via FormulaSAT.sat q k ↔ P = NP :=
  sat_iff hq hk ((poly_iff le).mpr few)

end Knowing.Probes
