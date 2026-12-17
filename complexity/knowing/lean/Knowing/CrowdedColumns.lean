import Knowing.HiddenRows

/-! # A square array of rows contains many columns rich in repeated keys -/

noncomputable section
namespace Knowing.RowSearch
open Finset
open scoped Classical

variable {J K : Type} [Fintype J]

def fibre (a : J × J → K) (v : K) := univ.filter fun x => a x = v

def large_keys (a : J × J → K) (z : J) :=
  univ.filter fun i => 2 < (fibre a (a (i,z))).card

def useful (a : J × J → K) (z : J) := Fintype.card J ≤ 2*(large_keys a z).card

def has_pair {X : Type} (a : X → K) (U : Finset X) :=
  ∃ x ∈ U, ∃ y ∈ U, x ≠ y ∧ a x = a y

def stripe (z : J) := univ.image fun i : J => (i,z)

theorem many_useful [Nonempty J] [Fintype K] (a : J × J → K)
    (dense : 8*Fintype.card K ≤ Fintype.card J * Fintype.card J) :
    Fintype.card J ≤ 2 * (univ.filter (useful a)).card := by
  let m := Fintype.card J
  let sparse (x : J × J) := (fibre a (a x)).card ≤ 2
  let thin := univ.filter sparse
  have total : thin.card ≤ 2*Fintype.card K := by
    let U (v : K) := if (fibre a v).card ≤ 2 then fibre a v else ∅
    have sub : thin ⊆ univ.biUnion U := by
      intro x hx
      refine mem_biUnion.mpr ⟨a x,mem_univ _,?_⟩
      rw [show U (a x) = fibre a (a x) from ite_eq_left (mem_filter.mp hx).2]
      exact mem_filter.mpr ⟨mem_univ _,rfl⟩
    have bound (v) (_ : v ∈ univ) : (U v).card ≤ 2 := by
      unfold U
      split <;> simp_all only [card_empty,Nat.zero_le]
    exact (card_le_card sub).trans (card_biUnion_le.trans
      ((sum_le_sum bound).trans_eq (by simp [mul_comm])))
  let lost (z : J) := univ.filter fun i => sparse (i,z)
  have summed : ∑ z, (lost z).card = thin.card := by
    simp only [lost,thin,card_filter,Fintype.sum_prod_type]
    exact sum_comm
  let D := univ.filter fun z => ¬useful a z
  have cap (z) (h : z ∈ D) : m ≤ 2*(lost z).card := by
    have bad : ¬m ≤ 2*(large_keys a z).card := (mem_filter.mp h).2
    have eq : (lost z).card + (large_keys a z).card = m := by
      simp only [lost,large_keys,sparse,m,← not_le]
      rw [card_filter_add_card_filter_not,card_univ]
    omega
  have bad : D.card*m ≤ 2*thin.card := by
    calc
      _ = ∑ _ ∈ D, m := by simp
      _ ≤ ∑ z ∈ D, 2*(lost z).card := sum_le_sum cap
      _ ≤ ∑ z, 2*(lost z).card := sum_le_sum_of_subset (subset_univ D)
      _ = _ := by rw [← mul_sum,summed]
  have rest : (univ.filter (useful a)).card + D.card = m :=
    (card_filter_add_card_filter_not (useful a)).trans card_univ
  have half : 2*D.card ≤ m := by
    apply Nat.le_of_mul_le_mul_right _ (show 0 < m from Fintype.card_pos)
    change 8*Fintype.card K ≤ m*m at dense
    rw [mul_assoc]
    omega
  change m ≤ _
  omega


def companions (a : J × J → K) (z : J) :=
  (large_keys a z).biUnion fun i => (fibre a (a (i,z))).erase (i,z)

theorem many_others (a : J × J → K) (z : J) (good : useful a z)
    (no : ¬has_pair a (stripe z)) : Fintype.card J ≤ (companions a z).card := by
  let D (i) := (fibre a (a (i,z))).erase (i,z)
  have each (i) (m : i ∈ large_keys a z) : 2 ≤ (D i).card := by
    have big := (mem_filter.mp m).2
    have inside : (i,z) ∈ fibre a (a (i,z)) := mem_filter.mpr ⟨mem_univ _,rfl⟩
    unfold D
    rw [card_erase_of_mem inside]
    omega
  have here (i : J) : (i,z) ∈ stripe z := mem_image.mpr ⟨i,mem_univ _,rfl⟩
  have dis : Set.PairwiseDisjoint (large_keys a z : Set J) D := by
    intro i _ j _ diff
    apply disjoint_left.mpr
    intro p mi mj
    have x : a p = a (i,z) := (mem_filter.mp (mem_erase.mp mi).2).2
    have y : a p = a (j,z) := (mem_filter.mp (mem_erase.mp mj).2).2
    exact no ⟨_,here i,_,here j,fun e => diff (congrArg Prod.fst e),x.symm.trans y⟩
  refine (show Fintype.card J ≤ 2*(large_keys a z).card from good).trans ?_
  rw [companions,card_biUnion dis]
  exact le_trans (le_of_eq (by simp [mul_comm] :
    2*(large_keys a z).card = ∑ _ ∈ large_keys a z, 2)) (sum_le_sum each)

def draw (z : J) (f : J → J × J) := stripe z ∪ univ.image f

theorem draw_cost (z : J) (f : J → J × J) :
    (draw z f).card ≤ 2 * Fintype.card J := by
  rw [two_mul,← card_univ]
  exact (card_union_le ..).trans (Nat.add_le_add card_image_le card_image_le)

theorem no_pair {a : J × J → K} {z : J} {f : J → J × J} (no : ¬has_pair a (draw z f)) :
    ¬has_pair a (stripe z) ∧ ∀ i, f i ∉ companions a z := by
  constructor
  · rintro ⟨x,m,y,n,h,e⟩
    exact no ⟨_,mem_union_left _ m,_,mem_union_left _ n,h,e⟩
  intro j hit
  obtain ⟨i,_,m⟩ := mem_biUnion.mp hit
  obtain ⟨ne,other⟩ := mem_erase.mp m
  exact no ⟨_,mem_union_right _ (mem_image_of_mem _ (mem_univ j)),
    _,mem_union_left _ (mem_image.mpr ⟨i,mem_univ _,rfl⟩),ne,(mem_filter.mp other).2⟩

end Knowing.RowSearch
