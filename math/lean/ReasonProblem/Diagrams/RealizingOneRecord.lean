import ReasonProblem.Diagrams.OnlyAFiniteBeginning

/-! A complete record of any finite collection of observations is
realized by a single finite ratio and puts no restriction on the bits beyond
some finite beginning. -/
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

variable {a : Record}

theorem recordedTogether (g : Splits r) (h : recordedAt (answers F r) a) :
    Lasts F r (fun v => recordedAt (reading s (put F v)) a) := by
  induction a with
  | blank => exact Lasts.given F r fun _ _ => trivial
  | decide _ _ _ _ _ ih => exact (recorded g h.1).both (ih h.2)

theorem remainsTogether (h : Lasts F r (fun v => recordedAt (reading s (put F v)) a)) :
    recordedAt (answers F r) a := by
  induction a with
  | blank => trivial
  | decide _ _ _ b _ ih =>
    exact ⟨remains (b := b) (h.map fun _ z => z.1),ih (h.map fun _ z => z.2)⟩

theorem finiteRecord (g : Splits r) (h : recordedAt (answers F r) a) :
    (∃ v, Allowed v ∧ Extends s (reading s (put F v)) a) ∧
    ∃ n, ∀ q, Splits q → Before r q n → Extends s (answers F q) a := by
  have p := recordedTogether g h
  obtain ⟨v,u,k⟩ := p.exampleAt
  obtain ⟨m,t⟩ := p.finite
  exact ⟨⟨v,u,lawfulAt F u,k⟩,m,fun q d b => ⟨allLaws F d,remainsTogether (t q b)⟩⟩

theorem runLasts {b : Bool} {t : Tree} (g : Splits r) (h : Tree.Gives (answers F r) b t) :
    Lasts F r (fun v => Tree.Gives (reading s (put F v)) b t) := by
  induction t with
  | out _ => exact Lasts.given F r fun _ _ => h
  | ask _ _ _ _ _ l m =>
    rcases h with ⟨i,k⟩|⟨i,k⟩
    · exact ((agreeStrict g i).both (l k)).map fun _ => Or.inl
    exact ((agreeStrict g i).both (m k)).map fun _ => Or.inr

theorem finiteTests (g : Splits r) (a : Sign) :
    Lasts F r (fun v => ∀ u, Listed a u →
      ∃ b, Signals (r u) b ∧ Tree.Gives (reading s (put F v)) b (Reader F u)) := by
  induction a with
  | tip => exact Lasts.given F r (fun _ _ u h => (initially u h).elim)
  | fork i t _ k =>
    obtain ⟨b,l,m⟩ := retrieves F g i
    apply ((runLasts g m).both k).map
    intro v e u w
    rcases Patterns.listed.mp w with rfl|a
    · exact ⟨b,l,e.1⟩
    exact e.2 _ a

end Interval.Possibility

end ReasonProblem.Diagrams.Reflection
