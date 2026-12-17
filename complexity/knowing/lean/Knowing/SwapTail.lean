import Knowing.SwapLower

/-! # Bounding all contributions beyond the first transpositions -/

noncomputable section
namespace Knowing.Unnamed
open Finset
open scoped Classical

open Equiv MulAction
namespace SwapCode

variable {V : Type} [Fintype V]

theorem fixed_incident (p : Perm V) (x : V) (fixed : p x = x) :
    (moved p).card ≤ (star p x).card := by
  have ne (y : ↥(moved p)) : p y.val ≠ y.val := (mem_filter.mp y.property).2
  have diff (y : ↥(moved p)) : x ≠ y.val := fun eq => ne y (eq ▸ fixed)
  let e : ↥(moved p) → Pair V := fun y => ⟨{x,y.val},by simp [diff y]⟩
  have hit (y : ↥(moved p)) : e y ∈ star p x := by
    refine mem_filter.mpr ⟨mem_filter.mpr ⟨mem_univ _,?_⟩,by simp [e]⟩
    intro eq
    have h : p y.val ∈ (onPairs p (e y)).val :=
      mem_map.mpr ⟨y.val,by simp [e],rfl⟩
    rw [eq] at h
    have away : p y.val ≠ x := fun h => diff y (p.injective (fixed.trans h.symm))
    simp [e,away,ne y] at h
  let f : ↥(moved p) → ↥(star p x) := fun y => ⟨e y,hit y⟩
  have inj : Function.Injective f := by
    intro v w eq
    have h : e v = e w := congrArg Subtype.val eq
    have m : v.val ∈ (e v).val := by simp [e]
    rw [h] at m
    exact Subtype.ext (by simpa [e,(diff v).symm] using m)
  simpa using Fintype.card_le_of_injective f inj

theorem sharper (p : Perm V) :
    (moved p).card * (Fintype.card V - 2 + (Fintype.card V - (moved p).card))
       ≤ 2 * (changed p).card := by
  have other (x : V) (h : x ∈ (moved p)ᶜ) : (moved p).card ≤ (star p x).card :=
    fixed_incident p x (by simpa [moved] using h)
  rw [mul_comm 2,← double_count,← sum_add_sum_compl (moved p),mul_add]
  have left := sum_le_sum (s:=moved p) (fun x hx => incident p x hx)
  have right := sum_le_sum (s:=(moved p)ᶜ) other
  rw [sum_const,Nat.nsmul_eq_mul] at left
  rw [sum_const,Nat.nsmul_eq_mul,card_compl,mul_comm] at right
  exact add_le_add left right

theorem small_support (p : Perm V) {b : ℕ} (room : 4*b+2 ≤ Fintype.card V)
    (enough : 8 ≤ Fintype.card V) (lo : 3 ≤ (moved p).card)
    (hi : (moved p).card ≤ 4) :
    Fintype.card (fixedBy (Graph V) p) * 2^(5*b) ≤ Fintype.card (Graph V) := by
  rw [total, ← Fintype.card_finset_len]
  apply saves
  have h := (Nat.mul_le_mul_right _ lo).trans (sharper p)
  omega

theorem batch_tail (V : Type) [Fintype V] (a b : ℕ) (lo : 3 ≤ a)
    (room : 4*b+2 ≤ Fintype.card V) (enough : 8 ≤ Fintype.card V)
    (fits : Fintype.card V ^ 2 ≤ 2^b) :
    mass V a * 2^(5*b) ≤ (Fintype.card V ^ 2)^5 * Fintype.card (Graph V) := by
  by_cases small : a ≤ 4
  · unfold mass
    rw [sum_mul]
    have h := sum_le_sum (s:=batch V a) (fun p hp =>
      small_support p room enough
        (by rw [(mem_filter.mp hp).2]; exact lo)
        (by rw [(mem_filter.mp hp).2]; exact small))
    rw [sum_const,Nat.nsmul_eq_mul] at h
    apply h.trans
    apply Nat.mul_le_mul_right
    apply (few_names V a).trans
    exact Nat.pow_le_pow_right (show 0 < Fintype.card V^2 by
      have : 0 < Fintype.card V := by omega
      positivity) (by omega)
  obtain ⟨k,rfl⟩ := Nat.exists_eq_add_of_le (show 5 ≤ a by omega)
  have h := one_batch V (5+k) b room
  rw [pow_add,pow_add,←mul_assoc] at h
  rw [mul_comm 5 b,pow_mul]
  apply Nat.le_of_mul_le_mul_right _ (show 0 < (2^b)^k by positivity)
  apply h.trans
  rw [mul_right_comm _ (Fintype.card (Graph V))]
  exact Nat.mul_le_mul_right _ (Nat.mul_le_mul_left _ (Nat.pow_le_pow_left fits k))

theorem next_moved {p : Perm V} {v : V} (h : v ∈ moved p) :
    p v ∈ moved p := mem_filter.mpr ⟨mem_univ _,fun he => (mem_filter.mp h).2 (p.injective he)⟩

theorem one_empty (V : Type) [Fintype V] : mass V 1 = 0 := by
  have hempty : batch V 1 = ∅ := by
    apply eq_empty_iff_forall_notMem.mpr
    intro p hp
    obtain ⟨v,hv⟩ := card_eq_one.mp (mem_filter.mp hp).2
    have h : v ∈ moved p := by simp [hv]
    exact (mem_filter.mp h).2 (by simpa [hv] using next_moved h)
  simp [mass,hempty]

theorem pair_only (p : Perm V) {x y : V} (h : moved p = {x,y}) (ne : x ≠ y) :
    p = swap x y := by
  ext v
  by_cases hv : v ∈ moved p
  · have diff := (mem_filter.mp hv).2
    have image := next_moved hv
    simp only [h,mem_insert,mem_singleton] at hv image
    rcases hv with rfl|rfl
    · rw [swap_apply_left]
      exact image.resolve_left diff
    · rw [swap_apply_right]
      exact image.resolve_right diff
  have fix : p v = v := by simpa [moved] using hv
  simp only [h,mem_insert,mem_singleton,not_or] at hv
  rw [fix,swap_apply_of_ne_of_ne hv.1 hv.2]

theorem pair_bound (V : Type) [Fintype V] :
    mass V 2 ≤ (Fintype.card V).choose 2 *
      2^((Fintype.card V).choose 2 - (Fintype.card V - 2)) := by
  let f : ↥(batch V 2) → Pair V := fun p => ⟨moved p.val,(mem_filter.mp p.property).2⟩
  have inj : Function.Injective f := by
    intro p q h
    obtain ⟨x,y,ne,he⟩ := card_eq_two.mp (f p).property
    apply Subtype.ext
    exact (pair_only _ he ne).trans (pair_only _ ((congrArg Subtype.val h).symm.trans he) ne).symm
  have bound := Fintype.card_le_of_injective f inj
  rw [Fintype.card_coe,Fintype.card_finset_len] at bound
  unfold mass
  have h (p : Perm V) (hp : p ∈ batch V 2) :
      Fintype.card (fixedBy (Graph V) p) =
        2^((Fintype.card V).choose 2 - (Fintype.card V - 2)) := by
    obtain ⟨x,y,ne,he⟩ := card_eq_two.mp (mem_filter.mp hp).2
    rw [pair_only p he ne,fixed_count ne]
  rw [sum_congr rfl h,sum_const,Nat.nsmul_eq_mul]
  exact Nat.mul_le_mul_right _ bound

/-- Normalize by 2 to the number of edges. The residual is at most n^11 / 2^(5b). -/
theorem upper_correction (V : Type) [Fintype V] (b : ℕ)
    (room : 4*b+2 ≤ Fintype.card V) (enough : 8 ≤ Fintype.card V)
    (fits : Fintype.card V ^ 2 ≤ 2^b) :
    (Fintype.card (Shape V) * (Fintype.card V).factorial) * 2^(5*b) ≤
      (2^((Fintype.card V).choose 2) + (Fintype.card V).choose 2 *
        2^((Fintype.card V).choose 2 - (Fintype.card V - 2))) * 2^(5*b) +
      Fintype.card V^11 * 2^((Fintype.card V).choose 2) := by
  have h0 : mass V 0 ≤ Fintype.card (Graph V) := by
    simpa using one_batch V 0 b room
  have tail := sum_le_sum (s:=range (Fintype.card V - 2)) fun i _ =>
    batch_tail V (i+1+1+1) b (by omega) room enough fits
  rw [← sum_mul,sum_const,card_range,Nat.nsmul_eq_mul] at tail
  have ht := tail.trans (Nat.mul_le_mul_right _ (Nat.sub_le (Fintype.card V) 2))
  rw [← mul_assoc,←pow_mul,←pow_succ',total] at ht
  have pair := pair_bound V
  rw [total] at h0
  rw [orbits,show Fintype.card V + 1 = (Fintype.card V-2) + 1 + 1 + 1 by omega,
      sum_range_succ',sum_range_succ',sum_range_succ',one_empty]
  rw [add_zero,add_assoc,add_comm (mass V (0+1+1)), add_mul,add_comm]
  exact Nat.add_le_add (Nat.mul_le_mul_right _ (Nat.add_le_add h0 pair)) ht

end SwapCode

end Knowing.Unnamed
