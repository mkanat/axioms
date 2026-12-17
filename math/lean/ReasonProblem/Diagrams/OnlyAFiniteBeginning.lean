import ReasonProblem.Diagrams.ExactlyTheReadablePatterns

/-! A witness interval for a finite observation remains a witness after
any change to later bits. -/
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

def Before (r q : Row) (n : Count) := ∀ u : Sign, u.label <ₙ n → (r u ↔ q u)

variable {q : Row} {m : Count} {e : Window}

theorem Before.earlier (h : Before r q n) (k : m ≤ₙ n) : Before r q m :=
  fun _ t => h _ (t.then_le k)

theorem Move.agrees (a : Move F r n d e) (k : Before r q (next n)) :
    Move F q n d e := by
  obtain ⟨u,b,t,l,g,m,w⟩ := a
  have z : u.label <ₙ next n := l.symm ▸ before n
  exact ⟨u,b,t,l,(show b = true ↔ r u from g).trans (k u z),m,w⟩

theorem Stage.agrees (a : Stage F r n d) (k : Before r q n) : Stage F q n d := by
  induction a with
  | base => exact .base
  | step _ h j => exact (j (k.earlier (le_next _))).step (h.agrees k)

theorem Lasts.finite (a : Lasts F r P) : ∃ n, ∀ q, Before r q n → Lasts F q P := by
  obtain ⟨n,_,t,v⟩ := a
  exact ⟨n,fun _ k => (t.agrees k).lasts v⟩

theorem recorded {b : Response} (g : Splits r) (h : Space.answers (answers F r) p x y b) :
    Lasts F r (fun v => Space.answers (reading s (put F v)) p x y b) := by
  cases b with
  | left | right => exact agreeStrict g h
  | tie => exact (atQuestion.mp h.1).both (atQuestion.mp h.2)

theorem remains {b : Response} (t : Lasts F r (fun v => Space.answers (reading s (put F v)) p x y b)) :
    Space.answers (answers F r) p x y b := by
  cases b with
  | left | right => exact survives t
  | tie => exact ⟨atQuestion.mpr (t.map fun _ a => a.1),atQuestion.mpr (t.map fun _ a => a.2)⟩

end Interval.Possibility

end ReasonProblem.Diagrams.Reflection
