import Reverse.Count
import Reverse.Trees
import Reverse.Interpolation
import Reverse.Small

/-! The upper interval for each universe of size at least eight.

Put differences meeting 0 or 1 in the low block, put {2,3} in the middle,
and put all remaining differences in the high block. Each high difference
shares an endpoint with four low differences. These optional comparisons
cover the gap to the previous universe's capacity. -/

namespace Reverse
open Finset Inference

namespace Large

def low (n : ℕ) := (diffs n).filter fun e => 0 ∈ e ∨ 1 ∈ e
def high (n : ℕ) := (diffs n).filter fun e => 0 ∉ e ∧ 1 ∉ e ∧ e ≠ {2,3}
def mid : V := {2,3}

private theorem pair_mem {i j n : ℕ} (hi : i < n) (hj : j < n) (ne : i ≠ j) :
    ({i,j} : V) ∈ diffs n :=
  mem_powersetCard.mpr
    ⟨insert_subset (mem_range.mpr hi) (singleton_subset_iff.mpr (mem_range.mpr hj)), card_pair ne⟩

/-- Attach each additional vertex to two distinct vertices in the original block. -/
private theorem expand {D E : Finset V} (h : DoubleTree D) (sub : D ⊆ E)
    (attachment : ∀ x ∈ E, x ∉ D → ∃ u ∈ D, ∃ v ∈ D, u ≠ v ∧
        ¬ Disjoint x u ∧ ¬ Disjoint x v) : DoubleTree E := by
  rw [← union_sdiff_of_subset sub]
  suffices ∀ S ⊆ E \ D, DoubleTree (D ∪ S) from this _ Subset.rfl
  intro S
  induction S using Finset.induction_on with
  | empty => simpa
  | @insert x S fresh ih =>
    intro incl
    obtain ⟨hx, hS⟩ := insert_subset_iff.mp incl
    obtain ⟨inE, outD⟩ := mem_sdiff.mp hx
    obtain ⟨u,hu,v,hv,ne,xu,xv⟩ := attachment x inE outD
    rw [union_insert]
    exact (ih hS).insert (mem_union_left _ hu) (mem_union_left _ hv) ne
      (by simp [fresh,outD]) xu xv

theorem low_trees {n : ℕ} (hn : 8 ≤ n) : DoubleTree (low n) := by
  apply expand baseU (filter_subset_filter _ (diffs_mono hn))
  intro x hx _
  obtain ⟨j,hj,h⟩ : ∃ j ∈ x, j = 0 ∨ j = 1 := by
    rcases (mem_filter.mp hx).2 with h|h
    · exact ⟨0,h,Or.inl rfl⟩
    · exact ⟨1,h,Or.inr rfl⟩
  refine ⟨{j,2},?_,{j,3},?_,?_,not_disjoint_iff.mpr ⟨j,hj,by simp⟩,
    not_disjoint_iff.mpr ⟨j,hj,by simp⟩⟩
  all_goals rcases h with rfl|rfl <;> decide

theorem high_trees {n : ℕ} (hn : 8 ≤ n) : DoubleTree (high n) := by
  induction n, hn using Nat.le_induction with
  | base => exact baseW
  | succ n hn ih =>
    apply expand ih (filter_subset_filter _ (diffs_mono (Nat.le_succ n)))
    intro x hx fresh
    obtain ⟨dx,hx⟩ := mem_filter.mp hx
    obtain ⟨sub,card⟩ := mem_powersetCard.mp dx
    have new : n ∈ x := by
      by_contra out
      apply fresh
      refine mem_filter.mpr ⟨mem_powersetCard.mpr ⟨?_,card⟩,hx⟩
      intro i hi
      have := mem_range.mp (sub hi)
      have ne : i ≠ n := by rintro rfl; contradiction
      exact mem_range.mpr (by omega)
    obtain ⟨a,ne,rfl⟩ := Inference.pair_of_mem card new
    have ha : a < n := by
      have := mem_range.mp (sub (show a ∈ ({n,a} : V) by simp))
      omega
    have good (b : ℕ) (hb : 4 ≤ b) (hb' : b ≤ 6) (h : a ≠ b) :
        ({a,b} : V) ∈ high n := by
      refine mem_filter.mpr ⟨pair_mem ha (by omega) h,?_,?_,?_⟩
      · simp only [mem_insert,mem_singleton] at hx ⊢
        omega
      · simp only [mem_insert,mem_singleton] at hx ⊢
        omega
      · intro eq
        have hb : b ∈ ({2,3} : V) := by rw [← eq]; simp
        simp at hb
        omega
    -- At least two of 4, 5, 6 differ from the old endpoint a.
    obtain ⟨b,c,hb,hc,hbc,hba,hca⟩ :
        ∃ b c : ℕ, (4 ≤ b ∧ b ≤ 6) ∧ (4 ≤ c ∧ c ≤ 6) ∧ b ≠ c ∧ a ≠ b ∧ a ≠ c := by
      by_cases h : a = 4
      · exact ⟨5,6,by omega⟩
      by_cases g : a = 5
      · exact ⟨4,6,by omega⟩
      exact ⟨4,5,by omega⟩
    refine ⟨{a,b},good _ hb.1 hb.2 hba,{a,c},good _ hc.1 hc.2 hca,?_,
      not_disjoint_iff.mpr ⟨a,by simp,by simp⟩,
      not_disjoint_iff.mpr ⟨a,by simp,by simp⟩⟩
    intro eq
    have : b ∈ ({a,c} : V) := by rw [← eq]; simp
    simp [Ne.symm hba,hbc] at this

private theorem mid_mem {n : ℕ} (hn : 8 ≤ n) : mid ∈ diffs n :=
  pair_mem (by omega) (by omega) (by decide)

theorem partition {n : ℕ} (hn : 8 ≤ n) :
    diffs n = low n ∪ {mid} ∪ high n := by
  ext t
  simp only [low, high, mem_union, mem_filter, mem_singleton]
  have h := mid_mem hn
  unfold mid at *
  grind

theorem disjoint {n : ℕ} : Disjoint (low n) (high n) := by
  simp [disjoint_left, low, high]
  grind

theorem middle_low {n : ℕ} : Disjoint (low n) {mid} := by
  simp [low,mid]

theorem middle_high {n : ℕ} : Disjoint ({mid} : Finset V) (high n) := by
  simp [high,mid]

theorem high_card {n : ℕ} (hn : 8 ≤ n) : (high n).card + 1 = (n-2).choose 2 := by
  let R := range n \ ({0,1} : V)
  have hR : R.card = n - 2 := by
    have sub : ({0,1} : V) ⊆ range n := insert_subset (mem_range.mpr (by omega))
      (singleton_subset_iff.mpr (mem_range.mpr (by omega)))
    rw [card_sdiff_of_subset sub,card_range,card_pair (by decide)]
  have mem : mid ∈ R.powersetCard 2 := by
    have a : 2 ∈ R := by simp [R]; omega
    have b : 3 ∈ R := by simp [R]; omega
    exact mem_powersetCard.mpr ⟨insert_subset a (singleton_subset_iff.mpr b),
      card_pair (by decide)⟩
  have eq : high n = (R.powersetCard 2).erase mid := by
    ext x
    simp only [high,mem_filter,mem_erase,mem_powersetCard,diffs,Individual.differences,mid]
    have iff : x ⊆ R ↔ x ⊆ range n ∧ 0 ∉ x ∧ 1 ∉ x := by
      simp only [R,subset_iff,mem_sdiff,mem_insert,mem_singleton]
      grind
    rw [iff]
    tauto
  rw [eq,card_erase_add_one mem,card_powersetCard,hR]

/-- Each adjacent pair with one endpoint in each block determines a distinct question. -/
private theorem cross_ge {U W : Finset V} (sep : Disjoint U W) :
    ((U ×ˢ W).filter (fun e => ¬ Disjoint e.1 e.2)).card ≤ (cross U W).card := by
  apply card_le_card_of_surjOn (fun e => if e.1 ∈ U then e else Prod.swap e)
  rintro ⟨u,w⟩ h
  obtain ⟨p,hit⟩ := mem_filter.mp h
  obtain ⟨hu,hw⟩ := mem_product.mp p
  have out : w ∉ U := disjoint_right.mp sep hw
  have ne : u ≠ w := fun e => out (e ▸ hu)
  obtain ⟨e,he,rfl|rfl⟩ := oriented (mem_union_left W hu) (mem_union_right U hw) ne hit
  · exact ⟨_,mem_filter.mpr ⟨he,Or.inl ⟨hu,hw⟩⟩,by simp [hu]⟩
  · exact ⟨_,mem_filter.mpr ⟨he,Or.inr ⟨hw,hu⟩⟩,by simp [out]⟩

theorem middle_bridges {n : ℕ} (hn : 8 ≤ n) :
    2 ≤ (cross (low n) {mid}).card ∧ 2 ≤ (cross {mid} (high n)).card := by
  have a : ({{0,2},{0,3}} : Finset V) ⊆ low n := by
    apply Subset.trans _ (show low 8 ⊆ low n from filter_subset_filter _ (diffs_mono hn))
    decide
  have b : ({{2,4},{3,4}} : Finset V) ⊆ high n := by
    apply Subset.trans _ (show high 8 ⊆ high n from filter_subset_filter _ (diffs_mono hn))
    decide
  constructor
  · apply le_trans _ (cross_ge middle_low)
    have ne : (({0,2},mid) : Q) ≠ ({0,3},mid) := by decide
    rw [← card_pair ne]
    apply card_le_card
    refine insert_subset ?_ (singleton_subset_iff.mpr ?_)
    · exact mem_filter.mpr ⟨mem_product.mpr ⟨a (by decide),by simp⟩,by decide⟩
    · exact mem_filter.mpr ⟨mem_product.mpr ⟨a (by decide),by simp⟩,by decide⟩
  · apply le_trans _ (cross_ge middle_high)
    have ne : ((mid,{2,4}) : Q) ≠ (mid,{3,4}) := by decide
    rw [← card_pair ne]
    apply card_le_card
    refine insert_subset ?_ (singleton_subset_iff.mpr ?_)
    · exact mem_filter.mpr ⟨mem_product.mpr ⟨by simp,b (by decide)⟩,by decide⟩
    · exact mem_filter.mpr ⟨mem_product.mpr ⟨by simp,b (by decide)⟩,by decide⟩

/-- Each choice of 0 or 1 and of an endpoint of a high difference gives one bridge. -/
theorem bridges {n : ℕ} (hn : 8 ≤ n) : 4 * (high n).card ≤ (cross (low n) (high n)).card := by
  let S := (high n).sigma (fun y => range 2 ×ˢ y)
  let f := fun p : Σ _ : V, ℕ × ℕ => (({p.2.1,p.2.2} : V),p.1)
  have valid (y : V) (hy : y ∈ high n) (j : ℕ) (hj : j ∈ y) : 2 ≤ j ∧ j < n := by
    obtain ⟨d,h0,h1,_⟩ := mem_filter.mp hy
    have m := mem_range.mp ((mem_powersetCard.mp d).1 hj)
    have a : j ≠ 0 := by rintro rfl; contradiction
    have b : j ≠ 1 := by rintro rfl; contradiction
    omega
  have size : S.card = 4 * (high n).card := by
    rw [card_sigma]
    exact (sum_congr rfl (g := fun _ => 4) (by
      intro y hy
      rw [card_product,card_range,(mem_powersetCard.mp (mem_filter.mp hy).1).2])).trans
      (by simp [Nat.mul_comm])
  rw [← size]
  apply le_trans _ (cross_ge disjoint)
  apply card_le_card_of_injOn f
  · rintro ⟨y,i,j⟩ h
    obtain ⟨hy,h⟩ := mem_sigma.mp h
    obtain ⟨hi,hj⟩ := mem_product.mp h
    have i2 : i < 2 := mem_range.mp hi
    have ⟨j2,jn⟩ := valid y hy j hj
    have hl : ({i,j} : V) ∈ low n := by
      apply mem_filter.mpr
      refine ⟨pair_mem (by omega) jn (by omega),?_⟩
      simp only [mem_insert,mem_singleton]
      omega
    exact mem_filter.mpr ⟨mem_product.mpr ⟨hl,hy⟩,
      not_disjoint_iff.mpr ⟨j,mem_insert_of_mem (mem_singleton_self _),hj⟩⟩
  · rintro ⟨y,i,j⟩ h ⟨z,k,l⟩ h' eq
    obtain ⟨hy,h⟩ := mem_sigma.mp h
    obtain ⟨hz,h'⟩ := mem_sigma.mp h'
    obtain ⟨hi,hj⟩ := mem_product.mp h
    obtain ⟨hk,hl⟩ := mem_product.mp h'
    have i2 : i < 2 := mem_range.mp hi
    have k2 : k < 2 := mem_range.mp hk
    have j2 := (valid y hy j hj).1
    have l2 := (valid z hz l hl).1
    obtain ⟨pairs,yz⟩ := Prod.mk.inj eq
    have a : i ∈ ({k,l} : V) := by rw [← pairs]; simp
    have b : j ∈ ({k,l} : V) := by rw [← pairs]; simp
    simp only [mem_insert,mem_singleton] at a b
    have : i = k := by omega
    have : j = l := by omega
    congr

/-- With n = 8 + a, twice the surplus of bridges is a² + 7a. -/
private theorem gap {n : ℕ} (hn : 8 ≤ n) :
    capacity n ≤ capacity (n-1) + 4 * (high n).card := by
  obtain ⟨a,rfl⟩ := Nat.exists_eq_add_of_le hn
  have h := high_card (show 8 ≤ 8 + a by omega)
  rw [show 8+a-2 = a+6 by omega,add_comm 8 a] at h
  unfold capacity
  rw [show 8+a-1=a+7 by omega,show 8+a-3=a+5 by omega,
    show a+7-3=a+4 by omega,add_comm 8 a]
  have H (t : ℕ) : 2 * (a+t+1).choose 2 = (a+t+1)*(a+t) := by
    rw [Nat.two_mul_choose_two, Nat.add_sub_cancel]
  have h₁ : 2 * (a+8).choose 2 = (a+8)*(a+7) := H 7
  have h₂ : 2 * (a+7).choose 2 = (a+7)*(a+6) := H 6
  have h₃ : 2 * (a+6).choose 2 = (a+6)*(a+5) := H 5
  nlinarith [congrArg (· * (a+5)) h₁,congrArg (· * (a+4)) h₂]

end Large

open Large

theorem large {n k b : ℕ} (hb : b ≤ n) (hn : 8 ≤ b)
    (lo : capacity (b-1) < k) (hi : k ≤ capacity b) : RankPossible n k := by
  obtain ⟨e,f⟩ := middle_bridges hn
  apply interpolate (diffs_mono hb) (partition hn) middle_low Large.disjoint middle_high
    (low_trees hn) (DoubleTree.singleton mid) (high_trees hn) e f
  · have := capacity_eq (show 3 ≤ b by omega)
    have := Large.gap hn
    have := bridges hn
    omega
  · have := capacity_eq (show 3 ≤ b by omega)
    omega

end Reverse
