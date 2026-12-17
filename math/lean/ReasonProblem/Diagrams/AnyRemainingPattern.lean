import ReasonProblem.Diagrams.RealizingOneRecord

/-! Every prescribed tail, including changes to infinitely many bits,
is compatible with all the finite observations already made. -/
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

def splice (n : Count) (r q : Row) (u : Sign) :=
  (u.label <ₙ n ∧ r u) ∨ (n ≤ₙ u.label ∧ q u)

theorem retained (n : Count) (r q : Row) : Before r (splice n r q) n := by
  intro u h
  exact ⟨fun k => .inl ⟨h,k⟩,fun w => w.elim And.right fun t => (t.1.not_lt h).elim⟩

theorem replaced {u : Sign} (h : n ≤ₙ u.label) (r q : Row) : splice n r q u ↔ q u :=
  ⟨fun w => w.elim (fun t => (h.not_lt t.1).elim) And.right,fun k => .inr ⟨h,k⟩⟩

theorem spliceCases {q : Row} (g : Splits r) (h : Splits q) (n : Count) :
    Splits (splice n r q) := by
  intro u
  rcases split_order u.label n with e|e
  · have t := retained n r q u e
    exact (g u).imp t.mp (not_congr t).mp
  exact (h u).imp (replaced e r q).mpr (not_congr (replaced e r q)).mpr

theorem anyTail {a : Record} (g : Splits r) (h : recordedAt (answers F r) a) :
    ∃ n, ∀ q, Splits q → ∃ t, Extends s t a ∧ Complete F t ∧
      ∀ u : Sign, n ≤ₙ u.label → (Consult F t u ↔ q u) := by
  obtain ⟨m,k⟩ := (finiteRecord g h).2
  refine ⟨m,fun q d => ?_⟩
  have w := spliceCases g d m
  exact ⟨_,k _ w (retained _ _ _),generates F w,fun _ t => (reads F w _).trans (replaced t _ _)⟩

end Interval.Possibility

end ReasonProblem.Diagrams.Reflection
