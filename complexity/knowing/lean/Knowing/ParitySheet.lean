import Knowing.ParityFrequencies
import Knowing.AcceptedSheets

/-! # A deterministic test accepts the sparse answers and rejects a low-bias sheet -/

noncomputable section
namespace Knowing.SparseParity
open Finset
open scoped Classical

open Blocks Batch Hash Fast Feedback Pairs

variable {m b h k t : ℕ} {v : Board m} {r : Bits m}

def evaluate (u a : Finset Word) : Bool := ∑ c ∈ a, decide (c ∈ u)

def FitsOn (v : Board m) (r : Bits m) (k : ℕ) (y : Masks m) :=
  ∃ a : Finset Word, a.card ≤ k ∧ ∀ i ∈ r, y i = evaluate (v i) a

def accepts (v : Board m) (r : Bits m) (b h k : ℕ) (y : Masks m) :=
  let t := rounds v k
  decide (8*failures (schedule v r b h t) y ≤ t)

theorem fits {y : Masks m} (ok : Valid v r b h k) (truth : FitsOn v r k y) :
    accepts v r b h k y = true := by
  obtain ⟨a,size,ans⟩ := truth
  let t := rounds v k
  let x := schedule v r b h t
  let g := fun c => univ.filter fun j => parity (x j) (entry v c) = true
  have sub : (univ.filter fun j => parity (x j) y = true) ⊆ a.biUnion g := by
    intro j hj
    by_contra no
    have zero (c) (hc : c ∈ a) : parity (x j) (entry v c) = 0 := by
      apply Bool.eq_false_iff.mpr
      intro e
      exact no (mem_biUnion.mpr ⟨c,hc,mem_filter.mpr ⟨mem_univ _,e⟩⟩)
    have same : parity (x j) y = false := by
      calc
        _ = ∑ i ∈ x j, ∑ c ∈ a, entry v c i :=
          sum_congr rfl fun i hi => ans i (((schedule_spec ok t).1 j).2 hi)
        _ = _ := by rw [sum_comm]; exact sum_eq_zero zero
    exact Bool.false_ne_true (same.symm.trans (mem_filter.mp hj).2)
  have num : failures x y ≤ k * (2*logWidth (sites v).card) :=
    (card_le_card sub).trans ((card_biUnion_le_card_mul _ _ _
      (fun c _ => infrequent ok c)).trans (Nat.mul_le_mul_right _ size))
  apply decide_eq_true
  refine (Nat.mul_le_mul_left 8 num).trans ?_
  unfold rounds
  nlinarith [Nat.zero_le (k*logWidth (sites v).card)]

theorem many_odd {J : Type} [Fintype J] {X : J → Masks m} {s : Bits m}
    (bias : BiasedAtMost 2 X) (ne : s.Nonempty) (z : Masks m) :
    Fintype.card J ≤ 4 * (univ.filter fun j => parity s (X j + z) = true).card := by
  let p := fun j => parity s (X j + z)
  have rel (j : J) : sign (p j) = sign (parity s (X j)) * sign (parity s z) := by
    simp only [p,parity,Pi.add_apply,sum_add_distrib]
    cases (∑ i ∈ s, X j i) <;> cases (∑ i ∈ s, z i) <;> norm_num [sign,Bool.add_eq_xor]
  have small : (2:ℤ) * |∑ j, sign (p j)| ≤ Fintype.card J := by
    simp_rw [rel]
    rw [← sum_mul,abs_mul,show |sign (parity s z)| = 1 by
      cases parity s z <;> norm_num [sign],mul_one]
    exact bias s ne
  have eq : (∑ j, sign (p j)) = (Fintype.card J:ℤ) -
      2*((univ.filter fun j => p j = true).card:ℤ) := by
    have one (j : J) : sign (p j) = 1 - 2*(if p j then (1:ℤ) else 0) := by
      cases p j <;> norm_num [sign]
    simp_rw [one]
    rw [sum_sub_distrib,← mul_sum]
    simp
  have upper := le_abs_self (∑ j, sign (p j))
  rw [eq] at upper small
  change Fintype.card J ≤ 4 * (univ.filter fun j => p j = true).card
  omega

theorem reject {J : Type} [Fintype J] {X : J → Masks m} (pos : 0 < Fintype.card J)
    (bias : BiasedAtMost 2 X) (ok : Valid v r b h k) (z : Masks m) :
    ∃ j, accepts v r b h k (X j + z) = false := by
  let t := rounds v k
  let x := schedule v r b h t
  have lt : 0 < t := rounds_pos ..
  have lower : t * Fintype.card J ≤ 4 * ∑ j, failures x (X j + z) := by
    have le := sum_le_sum (s:=univ) fun i (_ : i ∈ (univ : Finset (Fin t))) =>
      many_odd bias ((schedule_spec ok t).1 i).1 z
    rw [sum_const,card_univ,Fintype.card_fin,smul_eq_mul,← mul_sum] at le
    refine le.trans_eq ?_
    simp only [failures,x,card_filter]
    rw [sum_comm]
  by_contra! all
  have each (j : J) : 8 * failures x (X j + z) ≤ t :=
    of_decide_eq_true (Bool.eq_true_of_not_eq_false (all j))
  have endgame := sum_le_sum (s:=univ) (fun j _ => each j)
  rw [← mul_sum,sum_const,card_univ,smul_eq_mul,mul_comm (Fintype.card J)] at endgame
  have := Nat.mul_pos lt pos
  omega

end Knowing.SparseParity
