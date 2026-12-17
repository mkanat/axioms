import ReasonProblem.Diagrams.ChoosingTheQuarter

/-! Every finite request leads to a unique interval. No function of
infinitely many simultaneous choices is taken as an input. -/
namespace ReasonProblem.Diagrams.Reflection
open MembershipSyntax Current
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

namespace Interval.Possibility
open Sign Space Line Formation CollectionRatioSyntax

open Quantity CollectionOrderSyntax

inductive Stage {s : Sign} (F : Axis s) (r : Row) : Count → Window → Prop where
  | base : Stage F r zero (.start F)
  | step {n d e} : Stage F r n d → Move F r n d e → Stage F r (next n) e

variable {s : Sign} {F : Axis s} {r : Row} {n m : Count} {d e : Window}

theorem Stage.ready (a : Stage F r n d) : Window.Ready F d := by
  induction a with
  | base => exact Window.beginAt F
  | step _ h k => exact h.ready k

theorem Stage.view (a : Stage F r n d) :
    (n = zero ∧ d = .start F) ∨
    ∃ m e, n = next m ∧ Stage F r m e ∧ Move F r m e d := by
  cases a with
  | base => exact .inl ⟨rfl,rfl⟩
  | step b h => exact .inr ⟨_,_,rfl,b,h⟩

theorem Stage.initial (a : Stage F r zero d) : d = .start F :=
  a.view.elim And.right fun ⟨_,_,t,_⟩ => (Arithmetic.no_zero _ t.symm).elim

theorem Stage.previous (a : Stage F r (next n) d) :
    ∃ e, Stage F r n e ∧ Move F r n e d := by
  rcases a.view with ⟨k,_⟩|⟨_,_,u,h,j⟩
  · exact (Arithmetic.no_zero _ k).elim
  cases Arithmetic.cancel u
  exact ⟨_,h,j⟩

theorem Stage.unique (a : Stage F r n d) : ∀ {e}, Stage F r n e → d = e := by
  induction a with
  | base => exact fun k => k.initial.symm
  | step b h k =>
    intro e t
    obtain ⟨_,i,j⟩ := t.previous
    cases k i
    exact h.unique j

theorem Stage.nested (b : Stage F r m e) :
    ∀ {n d}, Stage F r n d → n ≤ₙ m → Window.Part F d e := by
  induction b with
  | base =>
    intro n d a h
    cases h.same (first _)
    cases a.initial
    exact .refl _ _
  | step b h k =>
    intro n d a i
    rcases i.cases with p|p
    · subst n
      cases a.unique (b.step h)
      exact .refl _ _
    exact (k a (lt_next.mp p)).trans h.included

theorem reaches (F : Axis s) (g : Splits r) : ∀ n, ∃ d, Stage F r n d := by
  apply Attach.every
  · exact ⟨_,.base⟩
  rintro n ⟨d,h⟩
  obtain ⟨e,k⟩ := move F g n d
  exact ⟨e,h.step k⟩

end Interval.Possibility

end ReasonProblem.Diagrams.Reflection
