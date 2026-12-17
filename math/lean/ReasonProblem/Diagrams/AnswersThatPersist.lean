import ReasonProblem.Diagrams.OneIntervalAtEachRequest

/-! Combine any two results by taking the later of their two finite
intervals. A result that persists has a witness among the rational assignments. -/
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

def Lasts (F : Axis s) (r : Row) (P : Ratio → Prop) :=
  ∃ n d, Stage F r n d ∧ ∀ v, d.In F v → P v

theorem Stage.lasts (h : Stage F r n d) (k : ∀ v, d.In F v → P v) : Lasts F r P :=
  ⟨n,d,h,k⟩

namespace Lasts

theorem given (F : Axis s) (r : Row) (k : ∀ v, Allowed v → P v) : Lasts F r P :=
  Stage.base.lasts (fun v t => k v ((Window.beginAt F).allowed t))

theorem exampleAt (h : Lasts F r P) : ∃ v, Allowed v ∧ P v := by
  obtain ⟨_,d,a,k⟩ := h
  exact ⟨_,a.ready.low.allowed,k _ .first⟩

theorem map (h : Lasts F r P) (k : ∀ v, P v → Q v) : Lasts F r Q := by
  obtain ⟨_,_,a,t⟩ := h
  exact a.lasts fun v u => k v (t v u)

theorem both (h : Lasts F r P) (k : Lasts F r Q) :
    Lasts F r (fun v => P v ∧ Q v) := by
  obtain ⟨n,_,a,t⟩ := h
  obtain ⟨m,_,b,u⟩ := k
  rcases split_order n m with e|e
  · exact b.lasts fun v j => ⟨t v (b.nested a e.le v j),u v j⟩
  exact a.lasts fun v j => ⟨t v j,u v (a.nested b e v j)⟩

theorem contradict (h : Lasts F r P) (k : Lasts F r (fun v => ¬P v)) : False :=
  let ⟨_,_,a,b⟩ := (h.both k).exampleAt
  b a

end Lasts

def positionOrder (F : Axis s) (x y : Sign) (c : Ratio) :=
  position F x c <ᵣ position F y c

theorem order (F : Axis s) (g : Splits r) (x y : Sign) :
    Lasts F r (positionOrder F x y) ∨ Lasts F r (positionOrder F y x) ∨
    Lasts F r (fun c => position F x c ≃ᵣ position F y c) := by
  obtain ⟨d,h⟩ := reaches F g (fork x y).label
  obtain ⟨e,k⟩ := move F g (fork x y).label d
  have t := h.step k
  rcases k.settled with ⟨l,m⟩|⟨l,m⟩|⟨l,m⟩
  · exact .inl (t.lasts fun _ a => Span.strict (linear F x) (linear F y) l m a)
  · exact .inr (.inl (t.lasts fun _ a => Span.strict (linear F y) (linear F x) l m a))
  exact .inr (.inr (t.lasts fun _ a => Span.equal (linear F x) (linear F y) l m a))

end Interval.Possibility

end ReasonProblem.Diagrams.Reflection
