import Knowing.ThinRestriction

/-! # Enough distinct cells give many private cells after a restriction -/

noncomputable section
namespace Knowing.RowSearch
open Finset
open scoped Classical

variable {X V : Type} {S : X → Finset V} {U W : Finset V}
    {E : Finset X} {q e h t a : ℕ}

theorem incidences (S : X → Finset V) (E : Finset X) (len : ∀ x, (S x).card ≤ q) :
    ∑ v ∈ E.biUnion S, (owners S E v).card ≤ E.card*q := by
  calc
    _ = ∑ v ∈ E.biUnion S, ∑ x ∈ E, if v ∈ S x then 1 else 0 := by
      simp only [owners,card_filter]
    _ = ∑ x ∈ E, ((E.biUnion S) ∩ S x).card := by
      rw [sum_comm]
      apply sum_congr rfl
      intro x _
      rw [← card_filter,filter_mem_eq_inter]
    _ ≤ ∑ _ ∈ E, q := sum_le_sum fun x _ => (card_le_card inter_subset_right).trans (len x)
    _ = _ := by simp

theorem double_count (S : X → Finset V) (E : Finset X) (len : ∀ x, (S x).card ≤ q) :
    2*(E.biUnion S).card ≤ E.card*q + (boundary S E).card := by
  let R := E.biUnion S
  have cap (v) (m : v ∈ R) :
      2 ≤ (owners S E v).card + if (owners S E v).card = 1 then 1 else 0 := by
    obtain ⟨x,mx,hx⟩ := mem_biUnion.mp m
    have pos : 0 < (owners S E v).card := card_pos.mpr ⟨x,mem_filter.mpr ⟨mx,hx⟩⟩
    split <;> omega
  have sum := sum_le_sum cap
  rw [sum_add_distrib,← card_filter,sum_const,smul_eq_mul,mul_comm] at sum
  exact sum.trans (Nat.add_le_add_right (incidences S E len) _)

theorem taken_bound (small : ∀ x ∈ E, (S x ∩ W).card ≤ e) :
    (boundary S E ∩ W).card ≤ E.card * e := by
  have sub : boundary S E ∩ W ⊆ E.biUnion fun x => S x ∩ W := by
    intro v m
    obtain ⟨b,f⟩ := mem_inter.mp m
    obtain ⟨x,hx,inS,_⟩ := unique_owner b
    exact mem_biUnion.mpr ⟨x,hx,mem_inter.mpr ⟨inS,f⟩⟩
  exact (card_le_card sub).trans (card_biUnion_le.trans ((sum_le_sum small).trans_eq (by simp)))

def expands (S : X → Finset V) (t a : ℕ) :=
  ∀ E : Finset X, E.card ≤ t+t → E.card * a ≤ (E.biUnion S).card

theorem still_live (enough : expands S t a) (len : ∀ x, (S x).card ≤ q)
    (budget : q + e + h ≤ a + a) (U : Finset X)
    (small : ∀ x ∈ U, (S x ∩ W).card ≤ e) : survives S U W t h := by
  intro E sub cap
  have x := enough E cap
  have y := double_count S E len
  have z := taken_bound (S:=S) (E:=E) (W:=W) (e:=e) fun i m => small i (sub m)
  have eq := card_sdiff_add_card_inter (boundary S E) W
  have cost := Nat.mul_le_mul_left E.card budget
  simp only [mul_add] at cost
  omega

end Knowing.RowSearch
