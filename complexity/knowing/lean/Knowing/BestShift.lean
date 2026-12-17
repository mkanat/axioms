import Knowing.MeanRayleigh

/-! # One of the sixteen codes recovers more than the cost of its direction -/

noncomputable section
namespace Knowing.SpectralCode
open Finset
open scoped Classical

variable {V : Type*} [Fintype V] {x : V → ℝ}

def net (A : V → V → ℝ) (w : V → ℝ) : ℝ :=
  reward A w (form A w / (square w)^2) / 2 -
    (7/10) * ((33/20)*Fintype.card V + square w/2)

private theorem tangent {A : V → V → ℝ} (entries : ∀ i j, (A i j)^2 ≤ 1)
    {w : V → ℝ} (pw : 0 < square w) (y : ℝ) :
    y/2 * quotient A w - y^2/4 -
    (7/10) * ((33/20)*Fintype.card V + square w/2) ≤ net A w := by
  unfold net quotient
  linarith [price entries pw, sq_nonneg (form A w / square w - y)]

/-- Gain and cost in natural logarithms. The additive overhead for
integer masses and headers is accounted for separately. -/
theorem exists_shift [Nonempty V] {A : V → V → ℝ} {L T : ℝ}
    (start : 0 ≤ T) (threshold : T ≤ L)
    (entries : ∀ i j, (A i j)^2 ≤ 1)
    (bound : ∀ z, 0 ≤ deficit A L z ∧ deficit A L z ≤ 2*L*square z)
    (len : square x = 3*(Fintype.card V : ℝ)/2)
    (near : deficit A L x ≤ square x) :
    ∃ s, ((887/1000)*T)^2/4 - 58*T - (7/10)*(2482/1000)*Fintype.card V ≤
      net A (rounded x s) := by
  let y := (887/1000)*T
  have m : 16 * (y - 129) ≤ ∑ s, quotient A (rounded x s) := by
    refine le_trans ?_ (mean (start.trans threshold) bound len near)
    unfold y
    linarith
  have h := sum_le_sum (s := univ) fun s _ => tangent entries (grid_pos len s) y
  obtain ⟨s,_,hs⟩ := exists_le_of_sum_le (univ_nonempty (α := Shift))
    (show (∑ _s : Shift, (((887/1000)*T)^2/4 - 58*T - (7/10)*(2482/1000)*Fintype.card V)) ≤
      ∑ s, net A (rounded x s) from by
        refine le_trans ?_ h
        simp only [sum_sub_distrib,← mul_sum,sum_add_distrib,div_eq_mul_inv,← sum_mul,
          sum_const,card_univ,nsmul_eq_mul,Shift,Fintype.card_fin,Nat.cast_ofNat]
        have mp := mul_le_mul_of_nonneg_left m (show 0 ≤ y by unfold y; positivity)
        unfold y at *
        linarith only [mp,start,lengths x len,Nat.cast_nonneg (α := ℝ) (Fintype.card V)])
  exact ⟨s,hs⟩

theorem margin (T n : ℝ) (room : 9*n ≤ T^2) :
    T^2/300 - 58*T ≤ ((887/1000)*T)^2/4 - 58*T - (7/10)*(2482/1000)*n := by
  linarith [sq_nonneg T]

end Knowing.SpectralCode
