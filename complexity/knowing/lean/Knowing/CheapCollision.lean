import Knowing.BooleanEncoder
import Knowing.MaskMoments

/-! # A collision after translating the sparse messages -/

noncomputable section
namespace Knowing.Encoder
open Finset
open scoped Classical

open Hash
open scoped symmDiff

variable {X Y Z : Type} [Fintype X] [Fintype Y] [Fintype Z]

def avg (f : X → ℝ) := (∑ x, f x) / Fintype.card X

theorem avg_add (f g : X → ℝ) :
    avg (fun x => f x + g x) = avg f + avg g := by
  rw [avg,avg,avg,sum_add_distrib,add_div]

omit [Fintype Y] in
theorem avg_sum (A : Finset Y) (f : X → Y → ℝ) :
    avg (fun x => ∑ i ∈ A, f x i) = ∑ i ∈ A, avg (fun x => f x i) := by
  unfold avg
  rw [sum_comm,sum_div]

theorem avg_le [Nonempty X] {f : X → ℝ} {a : ℝ} (h : ∀ x, f x ≤ a) :
    avg f ≤ a := by
  rw [avg,div_le_iff₀ (by positivity)]
  exact (sum_le_sum (s:=univ) fun i _ => h i).trans_eq (by
    rw [sum_const,card_univ,nsmul_eq_mul,mul_comm])

theorem avg_flip {n : ℕ} (S : Bits n) (f : Bits n → ℝ) :
    avg (fun x => f (x ∆ S)) = avg f := by
  unfold avg
  exact congrArg (· / (Fintype.card (Bits n):ℝ)) (Equiv.sum_comp (Deform.flip S) f)

theorem avg_mono {f g : X → ℝ} (le : ∀ x, f x ≤ g x) :
    avg f ≤ avg g :=
  div_le_div_of_nonneg_right (sum_le_sum fun x _ => le x) (by positivity)

/-- For each sparse message the expected cost over translations is small.
Some translation then admits two cheap messages with the same record. -/
theorem cheap_collision [Nonempty X] (c : X → Y → ℝ) (f : X → Y → Z)
    (pos : ∀ x y, 0 ≤ c x y) (low : ∀ y, avg (fun x => c x y) ≤ 1/16)
    (many : 2*Fintype.card Z < Fintype.card Y) :
    ∃ x y z, y ≠ z ∧ f x y = f x z ∧ c x y + c x z < 1/4 := by
  have bound : ∑ x, ∑ y, c x y ≤ ∑ _x : X, (Fintype.card Y:ℝ)*(1/16) := by
    rw [sum_comm]
    have a (y) : ∑ x, c x y ≤ 1/16 * (Fintype.card X:ℝ) :=
      (div_le_iff₀ (by positivity)).mp (low y)
    exact (sum_le_sum (s:=univ) (fun y _ => a y)).trans_eq (by
      rw [sum_const,sum_const,card_univ,card_univ,nsmul_eq_mul,nsmul_eq_mul]; ring)
  obtain ⟨x,_,hx⟩ := exists_le_of_sum_le univ_nonempty bound
  let R := univ.filter fun y => c x y < 1/8
  let T := univ.filter fun y => ¬c x y < 1/8
  have half : T.card ≤ R.card := by
    have sum : T.card + R.card = Fintype.card Y := by
      rw [add_comm]
      exact (card_filter_add_card_filter_not ..).trans card_univ
    have small : (T.card:ℝ)*(1/8) ≤ (Fintype.card Y:ℝ)*(1/16) := by
      rw [← nsmul_eq_mul,← sum_const]
      refine (sum_le_sum (g:=c x) (fun y hy => le_of_not_gt (mem_filter.mp hy).2)).trans ?_
      exact (sum_le_sum_of_subset_of_nonneg (subset_univ _) (fun y _ _ => pos x y)).trans hx
    have d : (2:ℝ)*T.card ≤ Fintype.card Y := by linarith
    have h : 2*T.card ≤ Fintype.card Y := by exact_mod_cast d
    omega
  have big : Fintype.card Z < Fintype.card ↥R := by
    have sum : R.card + T.card = Fintype.card Y :=
      (card_filter_add_card_filter_not ..).trans card_univ
    rw [Fintype.card_coe]
    omega
  obtain ⟨y,z,ne,e⟩ := Fintype.exists_ne_map_eq_of_card_lt (fun y : ↥R => f x y.val) big
  exact ⟨x,y.val,z.val,fun h => ne (Subtype.ext h),e,by
    linarith [(mem_filter.mp y.property).2,(mem_filter.mp z.property).2]⟩

end Knowing.Encoder
