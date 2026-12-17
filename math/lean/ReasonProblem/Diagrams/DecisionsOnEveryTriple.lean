import ReasonProblem.Diagrams.AnswersThatPersist

/-! All expressions take their turn. Comparing two midpoints settles a
comparison of sums. This suffices to decide both directions of each question. -/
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

def Settled (F : Axis s) (r : Row) (P : Ratio → Prop) :=
  Lasts F r P ∨ Lasts F r (fun v => ¬P v)

theorem Settled.and (h : Settled F r P) (k : Settled F r Q) :
    Settled F r (fun c => P c ∧ Q c) := by
  rcases h with l|l
  · exact k.imp l.both (fun t => t.map fun _ n d => n d.2)
  exact .inr (l.map fun _ n d => n d.1)

theorem Settled.or (h : Settled F r P) (k : Settled F r Q) :
    Settled F r (fun c => P c ∨ Q c) := by
  rcases h with l|l
  · exact .inl (l.map fun _ => Or.inl)
  exact k.imp (fun m => m.map fun _ => Or.inr)
    (fun m => (l.both m).map fun _ t d => d.elim t.1 t.2)

theorem earlier (F : Axis s) (g : Splits r) (x y : Sign) : Settled F r (positionOrder F x y) :=
  (order F g x y).imp id fun h => h.elim
    (fun t => t.map fun _ k => k.le.not_lt) fun t => t.map fun _ k => k.2.not_lt

theorem sums (F : Axis s) (g : Splits r) (x y z p : Sign) :
    Settled F r (fun c => position F x c +ᵣ position F y c <ᵣ position F z c +ᵣ position F p c) := by
  rcases order F g (bracket x y) (bracket z p) with h|h|h
  · exact .inl (h.map fun _ v => Ratio.Lt.of_not_le fun t => v.not_le (sum_iff.mpr t))
  · exact .inr (h.map fun _ v => (sum_iff.mp v.le).not_lt)
  exact .inr (h.map fun _ v => (sum_iff.mp v.2).not_lt)

theorem decidedAt (F : Axis s) (g : Splits r) (p x y : Sign) :
    Lasts F r (fun c => Favors (position F p c) (position F x c) (position F y c)) ∨
    Lasts F r (fun c => Prefers (position F p c) (position F y c) (position F x c)) :=
  ((earlier F g x y).and (sums F g p p x y)).or ((earlier F g y x).and (sums F g x y p p))

end Interval.Possibility

end ReasonProblem.Diagrams.Reflection
