import ReasonProblem.Diagrams.FiniteApproach

/-! Separated positions can be distinguished by comparing their midpoint with a
mixture close enough to the first endpoint. The mixture contains a third
individual so the two questions have distinct representatives. -/
namespace ReasonProblem.Diagrams.Reflection
open MembershipSyntax Current
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

namespace Interval
open Sign Space

namespace Line
open CollectionRatioSyntax Formation

open Quantity
variable {s i j k t : Sign} {f : Sign → Ratio}

structure Placement (s : Sign) (f : Sign → Ratio) : Prop where
  bounded : ∀ i, Listed s i → f i ≤ᵣ Ratio.one
  separate : ∀ i j, Listed s i → Listed s j → i ≠ j → ¬(f i ≃ᵣ f j)

variable (g : Placement s f)
include g

theorem stable : Space.Stable s (reading s f) := by
  intro p x y h
  obtain ⟨q,v⟩ := (strict f).mp h
  obtain ⟨n,_,l⟩ := v.robust
  obtain ⟨z,e,w⟩ := approach f (belowUnit f g.bounded q.1)
    (belowUnit f g.bounded q.2.2.1) n
  have k := l _ w
  obtain ⟨a,b,c,d,_,_,i,j,m,r,u,t,h'⟩ := q
  have q' : Ask s p x z := ⟨a,b,e.form a c,d,notSame f k.away,notSame f k.distinct,
    i,j,m,r,u,supports e (.inr t),h'⟩
  exact ⟨z,e,q',(strict f).mpr ⟨q',k⟩⟩

theorem smallMove (hi : Listed s i) (hj : Listed s j) (hk : Listed s k)
    (d : i ≠ j) :
    ∃ t, Later (point k) (point i) t ∧
      Favors (f i) (atSign f t) (mean (f i) (f j)) ∧
      Favors (f j) (mean (f i) (f j)) (atSign f t) := by
  have e := g.separate i j hi hj d
  have v := origin (x := f i) (y := mean (f i) (f j)) (by
    intro h
    have m := Formation.cancel ((unchanged _).link h)
    exact e m)
  have b := (towards (g.separate j i hj hi d.symm)).change
    (Ratio.same _) (swap _ _) (Ratio.same _)
  obtain ⟨l,u,_⟩ := v.robust
  obtain ⟨r,_,w⟩ := b.robust
  obtain ⟨t,p,m⟩ := approach f (a := point k) (b := point i)
    (g.bounded k hk) (g.bounded i hi) (plus l r)
  exact ⟨t,p,u _ (m.relax (le_sum _ _)),w _ (m.relax (le_sum_right _ _))⟩

theorem distinguish : Separates s (reading s f) := by
  intro i j k hi hj hk d
  obtain ⟨t,u,l,r⟩ := smallMove g hi hj hk d.1
  let m := bracket (point i) (point j)
  have a : Form s (point i) := .single hi
  have b : Form s (point j) := .single hj
  have v := u.form (.single hk) a
  have w : Uses t k := supports u (.inl (.one _))
  have x : Ask s (point i) t m :=
    ⟨a,v,.joint a b,fun e => d.2.1 (at_point.mp ((e.preserves _).mpr w)).symm,
      fun e => d.1 (at_point.mp ((e.preserves _).mpr (.right _ (.one _)))).symm,
      notSame f l.distinct,i,k,j,.one _,w,.right _ (.one _),d.2.1,d.1,d.2.2.symm⟩
  have y : Ask s (point j) m t :=
    ⟨b,.joint a b,v,fun e => d.1 (at_point.mp ((e.preserves _).mpr (.left _ (.one _)))),
      fun e => d.2.2 (at_point.mp ((e.preserves _).mpr w)).symm,
      notSame f r.distinct,j,i,k,.one _,.left _ (.one _),w,d.1.symm,d.2.2,d.2.1⟩
  exact ⟨t,m,x,y.reverse,fun h => ((strict f).mpr ⟨y,r⟩).2 (h.mp ⟨x,l.weak⟩)⟩

end Line

end Interval

end ReasonProblem.Diagrams.Reflection
