import ReasonProblem.Approximation.Crossing

/-! The first example beyond ratios. Descent is on the supplied
numerator. The even/odd alternative uses the extracted division proof. -/
namespace ReasonProblem.Quantity
open Current Arithmetic CollectionOrderSyntax Selection

theorem twice_mul (u v : Count) : twice u *ₙ v = twice (u *ₙ v) :=
  distribute u u v

theorem odd_square (x : Count) :
    next (twice x) *ₙ next (twice x) = next (twice (x +ₙ (x *ₙ next (twice x)))) := by
  rw [step_times,step_plus,twice_mul]
  unfold twice
  products
  rfl

theorem twice_square {x y : Count} (h : x *ₙ x = twice y) : ∃ z, x = twice z := by
  have e := (rebuild x).symm
  cases a : head x with
  | false =>
    rw [a] at e
    exact ⟨_,e⟩
  | true =>
    rw [a] at e
    change x = next (twice (rest x)) at e
    rw [e,odd_square] at h
    exact (Bool.false_ne_true (front_eq (a := false) (b := true) h.symm).1).elim

theorem descent_two : ∀ x y : Count, zero <ₙ y → x *ₙ x ≠ twice (y *ₙ y) := by
  apply descend (fun x => ∀ y, zero <ₙ y → x *ₙ x ≠ twice (y *ₙ y))
  intro x ih y hy e
  have py : zero <ₙ y *ₙ y := (hy.multiply hy : next zero *ₙ next zero ≤ₙ _)
  have smaller : y <ₙ x := by
    apply Lt.of_not_le
    intro q
    have d : y *ₙ y <ₙ twice (y *ₙ y) := by
      have t := (le_self (y *ₙ y)).add_lt py
      rw [end_plus] at t
      exact t
    exact d.not_le (e ▸ q.multiply q)
  obtain ⟨z,h⟩ := twice_square e
  have pos : zero <ₙ z := by
    apply Lt.of_not_le
    intro q
    rw [zero_iff q] at h
    exact (not_lt_zero _ (h ▸ smaller))
  rw [h,twice_mul,commute_times z,twice_mul] at e
  exact ih y smaller z pos (front_eq (a := false) (b := false) e).2.symm

end ReasonProblem.Quantity

namespace ReasonProblem.Measure.Name
open Current Arithmetic Quantity CollectionOrderSyntax CollectionRatioSyntax MeasureNotation

def two := Ratio.whole (next (next zero))
def rootTwo := (exactRatio two).root

theorem irrational_ratio (q : Ratio) : ¬q *ᵣ q ≃ᵣ two := by
  intro t
  have e := t.cross
  unfold two at e
  rw [Ratio.n_mul,Ratio.d_whole,times_one,Ratio.n_whole,Ratio.d_mul,step_times,one_times] at e
  exact descent_two q.num q.den (first _).raise e

theorem irrational (q : Ratio) : ¬rootTwo ≃ₘ exactRatio q := by
  intro h
  have e := (exact_mul _ _).flip.link ((h.flip.mul h.flip).link (root_square _))
  exact irrational_ratio q ⟨(exact_le _ _).mp e.1,(exact_le _ _).mp e.2⟩

end ReasonProblem.Measure.Name

namespace ReasonProblem.Measure.Name
open Current CollectionRatioSyntax MeasureNotation

theorem apart_square {x y : Name} (h : x *ₘ x <ₘ y *ₘ y) : x <ₘ y := by
  obtain ⟨i,j,e⟩ := h
  exact ⟨askFor x x i,askFor y y j,Ratio.Lt.of_not_le (fun a => e.not_le (a.mul a))⟩

theorem separate_ratio (q : Ratio) : exactRatio q <ₘ rootTwo ∨ rootTwo <ₘ exactRatio q := by
  have h := root_square (exactRatio two)
  rcases Ratio.trichotomy (q *ᵣ q) two with e|e
  · exact .inl (apart_square ((exact_mul _ _).1.then_apart
      (((exact_apart _ _).mpr e).then_le h.2)))
  have a := Ratio.Lt.of_not_le (fun k => irrational_ratio q ⟨k,e⟩)
  exact .inr (apart_square (h.1.then_apart
    (((exact_apart _ _).mpr a).then_le (exact_mul _ _).2)))

end ReasonProblem.Measure.Name
