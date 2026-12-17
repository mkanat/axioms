import ReasonProblem.Diagrams.CalculatingTheNextQuestion

/-! The stage bearing the address of a pair settles its order. All
later intervals preserve it. A comparison of sums is settled when the two
corresponding means have been compared. -/
namespace ReasonProblem.Diagrams.Reflection
open MembershipSyntax Current
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

namespace Interval.Possibility
open Sign Space Line Formation CollectionRatioSyntax

namespace Calculated
open Quantity CollectionOrderSyntax

variable {s p x y z : Sign} {F : Axis s} {r : Row} {n : Count} {d : Window} {c v : Ratio}

def deadline (x y : Sign) := next (fork x y).label

theorem orderIn {u : Sign} (h : Settles F u d) (l : d.In F c) (k : d.In F v) :
    positionOrder F (leftOf u) (rightOf u) c →
      positionOrder F (leftOf u) (rightOf u) v := by
  have a := linear F (leftOf u)
  have b := linear F (rightOf u)
  rcases h with ⟨i,j⟩|⟨i,j⟩|⟨i,j⟩
  · exact fun _ => Span.strict a b i j k
  · exact fun t => (t.not_le (Span.strict b a i j l).le).elim
  exact fun t => (t.not_le (Span.equal a b i j l).2).elim

theorem readyAt (h : Stage F r n d) {u : Sign} (m : next u.label ≤ₙ n) :
    ∃ e, Settles F u e ∧ Window.Part F e d := by
  induction h with
  | base => exact (not_lt_zero _ m).elim
  | @step i a b t w j =>
    rcases (Quantity.Le.lower m).cases with f|f
    · cases f
      exact ⟨_,w.settled,.refl _ _⟩
    obtain ⟨e,z,k⟩ := j f
    exact ⟨e,z,k.trans w.included⟩

theorem orderAt (h : Stage F r n d) (m : deadline x y ≤ₙ n) (a : d.In F c) (b : d.In F v) :
    positionOrder F x y c ↔ positionOrder F x y v := by
  obtain ⟨_,t,k⟩ := readyAt (u := fork x y) h m
  exact ⟨orderIn t (k c a) (k v b),orderIn t (k v b) (k c a)⟩

theorem sumOrder (x y p z : Ratio) : x +ᵣ y <ᵣ p +ᵣ z ↔ mean x y <ᵣ mean p z :=
  ⟨fun t => Ratio.Lt.of_not_le fun k => t.not_le (sum_iff.mp k),
    fun t => Ratio.Lt.of_not_le fun k => t.not_le (sum_iff.mpr k)⟩

theorem sumAt (h : Stage F r n d) (m : deadline (bracket x y) (bracket p z) ≤ₙ n)
    (a : d.In F c) (b : d.In F v) :
    position F x c +ᵣ position F y c <ᵣ position F p c +ᵣ position F z c ↔
    position F x v +ᵣ position F y v <ᵣ position F p v +ᵣ position F z v :=
  (sumOrder _ _ _ _).trans ((orderAt h m a b).trans (sumOrder _ _ _ _).symm)

end Calculated

end Interval.Possibility

end ReasonProblem.Diagrams.Reflection
