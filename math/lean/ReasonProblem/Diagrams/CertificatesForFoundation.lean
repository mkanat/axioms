import ReasonProblem.Diagrams.AFiniteRecordWithoutFoundation

/-! Every successful run of a comparison tree can be recorded.
This applies even to a lookup of the sentence of Foundation itself. A promise
that all such reports tell the truth changes what the record certifies. -/
namespace ReasonProblem.Diagrams.Reflection
open MembershipSyntax Current
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

namespace Interval.Possibility.Modification
open Sign Space Line Formation CollectionRatioSyntax
open Quantity CollectionOrderSyntax Target Target.Rearrangement Henkin SetProof

variable {s : Sign} {F : Axis s} {A B : OnSigns} {n : Count} {a : Record}

open FiniteProof

theorem onBranch {t : Tree} {r : Row} {b : Bool} (h : Tree.Gives r b t) :
    ∃ a, recordedAt r a ∧ ∀ p, recordedAt p a → Tree.Gives p b t := by
  induction t with
  | out => exact ⟨.blank,trivial,fun _ _ => h⟩
  | ask p x y _ _ l k =>
    rcases h with ⟨v,u⟩|⟨v,u⟩
    · obtain ⟨d,e,g⟩ := l u
      exact ⟨.decide p x y .left d,⟨v,e⟩,fun _ w => .inl ⟨w.1,g _ w.2⟩⟩
    obtain ⟨d,e,g⟩ := k u
    exact ⟨.decide p x y .right d,⟨v,e⟩,fun _ w => .inr ⟨w.1,g _ w.2⟩⟩

theorem noTest (m : A.Model) (t : Tree) (k : Tree.Gives (answers F A.bits) true t) :
    ∃ u, Lawful s u ∧ Complete F u ∧ Tree.Gives u true t ∧ Fault (decoded F u).view := by
  obtain ⟨_,d,l⟩ := onBranch k
  obtain ⟨u,⟨h,e⟩,p,_,q⟩ := afterAnyRecord m d zero
  exact ⟨u,h,p,l _ e,q⟩

theorem foundationReport (F : Axis s) (m : A.Model) :
    ∃ a, recordedAt (answers F A.bits) a ∧
      (∀ u, recordedAt u a → Tells F u (decoded F u) →
        (decoded F u).view.Tests SetLanguage.foundation) ∧
      ∃ t, Extends s t a ∧ Complete F t ∧ Fault (decoded F t).view ∧
        Consult F t (address SetLanguage.foundation Empty.elim) ∧ ¬Tells F t (decoded F t) := by
  have g := (reports F m.cases SetLanguage.foundation Empty.elim).mpr (m.2 _ .foundation)
  obtain ⟨a,h,d⟩ := onBranch g
  have l (u) (e : recordedAt u a) (w : Tells F u (decoded F u)) :
      (decoded F u).view.Tests SetLanguage.foundation :=
    (w SetLanguage.foundation Empty.elim).mp (d u e)
  obtain ⟨t,y,v,_,k⟩ := afterAnyRecord m h zero
  exact ⟨a,h,l,t,y,v,k,d _ y.2,fun w => k.2.2.1 (l t y.2 w)⟩

end Interval.Possibility.Modification

end ReasonProblem.Diagrams.Reflection
