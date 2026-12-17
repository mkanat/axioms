import ReasonProblem.Diagrams.RetrievingAnyBit

/-! A fixed set of finite comparison trees reads precisely the patterns
for which each individual question has a yes or no answer. Every comparison
made in a successful run is strict. -/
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

def Consult (F : Axis s) (a : Row) (u : Sign) := Tree.Gives a true (Reader F u)

def Complete (F : Axis s) (a : Row) := ∀ u, ∃ b, Tree.Gives a b (Reader F u)

theorem generates (F : Axis s) (g : Splits r) : Complete F (answers F r) := by
  intro u
  obtain ⟨b,_,k⟩ := retrieves F g u
  exact ⟨b,k⟩

theorem reads (F : Axis s) (g : Splits r) (u : Sign) :
    Consult F (answers F r) u ↔ r u := by
  obtain ⟨b,a,k⟩ := retrieves F g u
  exact ⟨fun t => a.mp (Tree.unique _ k t),fun h => by cases a.mpr h; exact k⟩

theorem Complete.each {a : Row} (h : Complete F a) : Splits (Consult F a) := by
  intro u
  obtain ⟨b,k⟩ := h u
  cases b
  · exact .inr fun t => Bool.false_ne_true (Tree.unique _ k t)
  exact .inl k

theorem patterns (F : Axis s) (r : Row) : Splits r ↔
    ∃ a, Lawful s a ∧ Complete F a ∧ ∀ u, Consult F a u ↔ r u := by
  refine ⟨fun g => ⟨_,allLaws F g,generates F g,reads F g⟩,?_⟩
  rintro ⟨a,_,h,k⟩ u
  exact (h.each u).imp (k u).mp (not_congr (k u)).mp

theorem three (h : Three s) : ∃ F : Axis s, ∀ r, Splits r →
    ∃ a, Lawful s a ∧ Complete F a ∧ ∀ u, Consult F a u ↔ r u := by
  obtain ⟨i,j,k,x,y,z,e⟩ := h
  exact ⟨⟨⟨i,x⟩,⟨j,y⟩,⟨k,z⟩,e⟩,fun _ => (patterns _ _).mp⟩

end Interval.Possibility

end ReasonProblem.Diagrams.Reflection
