import ReasonProblem.Diagrams.LawsOnFiniteQuestions

/-! A strict inequality on a window admits a single finite tolerance.
Take the smaller of two margins at the endpoints, using the sum of their
precision indices, and transport it by averaging. -/
namespace ReasonProblem.Diagrams.Reflection
open MembershipSyntax Current
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

namespace Interval.Possibility
open Sign Space Line Formation CollectionRatioSyntax

open Quantity CollectionOrderSyntax

variable {s : Sign} {F : Axis s} {r : Row} {n : Count} {d : Window}
  {P Q : Ratio → Prop} {p x y z : Sign}

variable {f g : Trace}

theorem margin (l : Linear f) (t : Linear g) (h : Lasts F r (fun v => f v <ᵣ g v)) :
    ∃ n, Lasts F r (fun v => f v +ᵣ Ratio.eps n <ᵣ g v) := by
  obtain ⟨_,d,a,k⟩ := h
  have x := Ratio.gap (k _ .first)
  have y := Ratio.gap (k _ .last)
  let i := Ratio.between (f (atSign F.positions d.lo)) (g (atSign F.positions d.lo))
  let j := Ratio.between (f (atSign F.positions d.hi)) (g (atSign F.positions d.hi))
  have m := l.add (constant (Ratio.eps (plus i j)))
  exact ⟨plus i j,a.lasts fun _ p => Span.strict m t
    (((Ratio.refl _).add (Ratio.smaller (le_sum i j))).then_lt x)
    (((Ratio.refl _).add (Ratio.smaller (le_sum_right i j))).then_lt y) p⟩

def Tolerates (x y : Ratio) (n : Count) :=
  (∀ z, Near x z n → z <ᵣ y) ∧ ∀ z, Near y z n → x <ᵣ z

theorem tolerates (l : Linear f) (t : Linear g) (h : Lasts F r (fun v => f v <ᵣ g v)) :
    ∃ n, Lasts F r (fun v => Tolerates (f v) (g v) n) := by
  obtain ⟨n,k⟩ := margin l t h
  exact ⟨n,k.map fun _ e =>
    ⟨fun _ j => j.2.then_lt e,fun _ j => Ratio.Lt.of_not_le fun w =>
      e.not_le (j.1.chain (w.add (Ratio.refl _)))⟩⟩

def Persists (p x y : Ratio) (n : Count) :=
  (∀ z, Near x z n → Favors p z y) ∧ ∀ z, Near y z n → Favors p x z

def Pref (F : Axis s) (p x y : Sign) (c : Ratio) :=
  Favors (position F p c) (position F x c) (position F y c)

theorem orientation (g : Splits r) (h : Lasts F r (Pref F p x y)) :
    Lasts F r (fun v => position F x v <ᵣ position F y v ∧
      position F p v +ᵣ position F p v <ᵣ position F x v +ᵣ position F y v) ∨
    Lasts F r (fun v => position F y v <ᵣ position F x v ∧
      position F x v +ᵣ position F y v <ᵣ position F p v +ᵣ position F p v) := by
  rcases earlier F g x y with l|l
  · exact .inl ((h.both l).map fun _ e => e.1.resolve_right fun k => e.2.not_le k.1.le)
  exact .inr ((h.both l).map fun _ e => e.1.resolve_left fun k => e.2 k.1)

end Interval.Possibility

end ReasonProblem.Diagrams.Reflection
