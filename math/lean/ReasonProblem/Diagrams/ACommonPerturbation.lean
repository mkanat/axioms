import ReasonProblem.Diagrams.OneMarginForTheInterval

/-! For a strict preference one finite precision works on the whole
retained interval. The approach to a participant uses one and the same
expression at every position. -/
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

theorem robust (g : Splits r) (h : Lasts F r (Pref F p x y)) :
    ∃ n, Lasts F r (fun v => Persists (position F p v) (position F x v) (position F y v) n) := by
  have a := (linear F p).add (linear F p)
  have b := (linear F x).add (linear F y)
  rcases orientation g h with k|k
  · obtain ⟨i,t⟩ := tolerates (linear F x) (linear F y) (k.map fun _ u => u.1)
    obtain ⟨j,w⟩ := tolerates a b (k.map fun _ u => u.2)
    exact ⟨plus i j,(t.both w).map fun _ e =>
      ⟨fun _ z => .inl ⟨e.1.1 _ (z.relax (le_sum _ _)),
        e.2.2 _ ((z.relax (le_sum_right _ _)).right _)⟩,
       fun _ z => .inl ⟨e.1.2 _ (z.relax (le_sum _ _)),
        e.2.2 _ ((z.relax (le_sum_right _ _)).left _)⟩⟩⟩
  obtain ⟨i,t⟩ := tolerates (linear F y) (linear F x) (k.map fun _ u => u.1)
  obtain ⟨j,w⟩ := tolerates b a (k.map fun _ u => u.2)
  exact ⟨plus i j,(t.both w).map fun _ e =>
    ⟨fun _ z => .inr ⟨e.1.2 _ (z.relax (le_sum _ _)),
      e.2.1 _ ((z.relax (le_sum_right _ _)).right _)⟩,
     fun _ z => .inr ⟨e.1.1 _ (z.relax (le_sum _ _)),
      e.2.1 _ ((z.relax (le_sum_right _ _)).left _)⟩⟩⟩

theorem commonApproach (F : Axis s) (a : Form s x) (b : Form s y) :
    ∀ n, ∃ t, Later x y t ∧ ∀ c, Allowed c → Near (position F y c) (position F t c) n := by
  apply Attach.every
  · refine ⟨bracket x y,.once,?_⟩
    intro c u
    have h := ((place F u).placed s).bounded
    exact startNear (belowUnit _ h b) (belowUnit _ h a)
  rintro _ ⟨t,k,e⟩
  exact ⟨bracket t y,.next k,fun c u => contract (e c u)⟩

theorem strictLasts (a : Ask s p x y) (t : Lasts F r (Pref F p x y)) :
    Strict (answers F r) p x y :=
  survives (t.map fun _ e => (Line.strict _).mpr ⟨a,e⟩)

theorem stable (F : Axis s) (g : Splits r) : Space.Stable s (answers F r) := by
  intro p x y h
  have a := permitted F r _ _ _ h.1
  have w : Lasts F r (Pref F p x y) :=
    (agreeStrict g h).map fun _ v => ((Line.strict _).mp v).2
  obtain ⟨n,b⟩ := robust g w
  obtain ⟨z,l,k⟩ := commonApproach F a.1 a.2.2.1 n
  have t : Lasts F r (Pref F p x z) :=
    (b.both (Lasts.given F r k)).map fun _ e => e.1.2 _ e.2
  obtain ⟨v,_,e⟩ := t.exampleAt
  obtain ⟨i,j,m,d,_,_,u,o,f,q,r',y',p'⟩ := a
  have h' : Ask s p x z :=
    ⟨i,j,l.form i m,d,notSame (put F v) e.away,notSame (put F v) e.distinct,
      u,o,f,q,r',supports l (.inr y'),p'⟩
  exact ⟨z,l,h',strictLasts h' t⟩

end Interval.Possibility

end ReasonProblem.Diagrams.Reflection
