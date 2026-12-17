import Knowing.FilteredError
import Mathlib.Data.Nat.Log

/-! # Dividing the non-singleton fibers into powers of two -/

noncomputable section
namespace Knowing.PublicFilter
open Finset
open scoped Classical

variable {X Y : Type} (f : X → Y) (S : Finset X) {p : ℕ}

def shared := S.filter fun x => 2 ≤ (fiber f S (f x)).card

def repeated := (S.image f).filter fun y => 2 ≤ (fiber f S y).card

def layer (j : ℕ) :=
  (repeated f S).filter fun y => Nat.log 2 (fiber f S y).card = j+1

def mass (T : Finset Y) := ∑ z ∈ T, (fiber f S z).card

theorem weight : mass f S (repeated f S) = (shared f S).card := by
  have maps : ∀ x ∈ shared f S, f x ∈ repeated f S := fun x h =>
    mem_filter.mpr ⟨mem_image_of_mem _ (mem_filter.mp h).1,(mem_filter.mp h).2⟩
  rw [card_eq_sum_card_fiberwise maps]
  refine sum_congr rfl fun z hz => congrArg _ ?_
  ext x
  have h := (mem_filter.mp hz).2
  simp only [fiber,shared,mem_filter] at h ⊢
  constructor
  · rintro ⟨hx,rfl⟩
    exact ⟨mem_filter.mpr ⟨hx,h⟩,rfl⟩
  rintro ⟨hx,e⟩
  exact ⟨(mem_filter.mp hx).1,e⟩

theorem bracket {j : ℕ} {z : Y} (hz : z ∈ layer f S j) :
    2*2^j ≤ (fiber f S z).card ∧ (fiber f S z).card < 4*2^j := by
  obtain ⟨hy,e⟩ := mem_filter.mp hz
  have h := (mem_filter.mp hy).2
  have l := Nat.pow_log_le_self 2 (show (fiber f S z).card ≠ 0 by omega)
  have b := Nat.lt_pow_succ_log_self (by decide : 1 < 2) (fiber f S z).card
  rw [e,pow_succ] at l
  rw [e,pow_succ,pow_succ] at b
  omega

theorem layer_mass (j : ℕ) :
    (2*2^j)*(layer f S j).card ≤ mass f S (layer f S j) ∧
     mass f S (layer f S j) ≤ 2*(2*2^j)*(layer f S j).card := by
  constructor
  · have h := sum_le_sum fun z hz => (bracket f S (j:=j) (z:=z) hz).1
    rw [sum_const,Nat.nsmul_eq_mul,mul_comm] at h
    exact h
  · have h := sum_le_sum fun z hz => (bracket f S (j:=j) (z:=z) hz).2.le
    rw [sum_const,Nat.nsmul_eq_mul] at h
    exact h.trans_eq (by ring)

theorem volume (size : S.card = 2^p) (j : Fin p) :
    2 * 2^j.val * 2^(p-(j.val+1)) = S.card := by
  rw [size,mul_comm 2,← pow_succ,← pow_add,Nat.add_sub_of_le j.isLt]

theorem layer_few (size : S.card = 2^p) (j : Fin p) :
    (layer f S j.val).card ≤ 2^(p-(j.val+1)) := by
  apply Nat.le_of_mul_le_mul_left _ (by positivity : 0 < 2*2^j.val)
  rw [volume S size j]
  refine (layer_mass f S _).1.trans ?_
  have sub : layer f S j.val ⊆ repeated f S := filter_subset _ _
  refine (sum_le_sum_of_subset sub).trans ?_
  change mass f S (repeated f S) ≤ _
  rw [weight]
  exact card_filter_le _ _


theorem account (size : S.card = 2^p) :
    (shared f S).card = ∑ j ∈ range p, mass f S (layer f S j) := by
  let g := fun z => Nat.log 2 (fiber f S z).card - 1
  have maps : ∀ z ∈ repeated f S, g z ∈ range p := by
    intro z hz
    have h := (mem_filter.mp hz).2
    have l := Nat.pow_log_le_self 2 (show (fiber f S z).card ≠ 0 by omega)
    have le : (fiber f S z).card ≤ 2^p := (card_filter_le ..).trans_eq size
    have high := (Nat.pow_le_pow_iff_right (show 1 < 2 by decide)).mp (l.trans le)
    have low := Nat.le_log_of_pow_le (b:=2) (x:=1) (by decide) h
    rw [mem_range]
    unfold g
    omega
  rw [← weight]
  unfold mass
  rw [← sum_fiberwise_of_maps_to maps]
  refine sum_congr rfl fun i _ => sum_congr ?_ fun _ _ => rfl
  ext z
  simp only [layer,mem_filter,g]
  refine and_congr_right fun hz => ?_
  have low := Nat.le_log_of_pow_le (b:=2) (x:=1) (by decide) (mem_filter.mp hz).2
  omega

theorem big_layer (size : S.card = 2^p) (pos : 0 < p) :
    ∃ j : Fin p, (shared f S).card ≤ p * mass f S (layer f S j.val) := by
  obtain ⟨j,hj,hi⟩ := (range p).exists_max_image (fun i => mass f S (layer f S i))
    ⟨0,mem_range.mpr pos⟩
  refine ⟨⟨j,mem_range.mp hj⟩,?_⟩
  rw [account f S size]
  simpa using sum_le_card_nsmul (range p) _ _ hi

end Knowing.PublicFilter
