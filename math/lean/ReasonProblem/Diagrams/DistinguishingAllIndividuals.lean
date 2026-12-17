import ReasonProblem.Diagrams.ACommonPerturbation

/-! The same pair of alternatives distinguishes two individuals over a
whole interval. All eight conditions now hold for a single answer relation. -/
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

variable {i j k : Sign}

theorem moving (F : Axis s) (g : Splits r) (hi : Listed s i) (hj : Listed s j)
    (hk : Listed s k) (d : i ≠ j) :
    ∃ t, Later (point k) (point i) t ∧
      Lasts F r (Pref F (point i) t (bracket (point i) (point j))) ∧
      Lasts F r (Pref F (point j) (bracket (point i) (point j)) t) := by
  let m := bracket (point i) (point j)
  have l : Lasts F r (Pref F (point i) (point i) m) := by
    apply Lasts.given
    intro c u
    have f := ((place F u).placed s).separate i j hi hj d
    exact origin (x := put F c i) (y := mean (put F c i) (put F c j))
      (fun e => f (Formation.cancel ((unchanged _).link e)))
  have a : Lasts F r (Pref F (point j) m (point i)) := by
    apply Lasts.given
    intro c u
    have f := ((place F u).placed s).separate j i hj hi d.symm
    exact (towards f).change (Ratio.same _) (swap _ _) (Ratio.same _)
  obtain ⟨p,v⟩ := robust g l
  obtain ⟨q,w⟩ := robust g a
  obtain ⟨t,e,z⟩ := commonApproach F (.single hk) (.single hi) (plus p q)
  have b := Lasts.given F r z
  exact ⟨t,e,(v.both b).map (fun _ h => h.1.1 _ (h.2.relax (le_sum _ _))),
    (w.both b).map (fun _ h => h.1.2 _ (h.2.relax (le_sum_right _ _)))⟩

theorem separates (F : Axis s) (g : Splits r) : Separates s (answers F r) := by
  intro i j k hi hj hk d
  obtain ⟨t,u,l,h⟩ := moving F g hi hj hk d.1
  let m := bracket (point i) (point j)
  have a : Form s (point i) := .single hi
  have b : Form s (point j) := .single hj
  have v := u.form (.single hk) a
  have w : Uses t k := supports u (.inl (.one _))
  obtain ⟨c,_,p⟩ := l.exampleAt
  obtain ⟨z,_,q⟩ := h.exampleAt
  have x : Ask s (point i) t m :=
    ⟨a,v,.joint a b,fun e => d.2.1 (at_point.mp ((e.preserves _).mpr w)).symm,
      fun e => d.1 (at_point.mp ((e.preserves _).mpr (.right _ (.one _)))).symm,
      notSame (put F c) p.distinct,i,k,j,.one _,w,.right _ (.one _),d.2.1,d.1,d.2.2.symm⟩
  have y : Ask s (point j) m t :=
    ⟨b,.joint a b,v,fun e => d.1 (at_point.mp ((e.preserves _).mpr (.left _ (.one _)))),
      fun e => d.2.2 (at_point.mp ((e.preserves _).mpr w)).symm,
      notSame (put F z) q.distinct,j,i,k,.one _,.left _ (.one _),w,d.1.symm,d.2.2,d.2.1⟩
  exact ⟨t,m,x,y.reverse,fun e => (strictLasts y h).2 (e.mp (strictLasts x l).1)⟩

theorem allLaws (F : Axis s) (g : Splits r) : Lawful s (answers F r) :=
  ⟨permitted F r,complete F g,invariant F g,transitive F g,agreement F g,
    separates F g,balance F g,stable F g⟩

end Interval.Possibility

end ReasonProblem.Diagrams.Reflection
