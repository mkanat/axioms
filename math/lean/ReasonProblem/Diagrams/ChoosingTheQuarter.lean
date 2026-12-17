import ReasonProblem.Diagrams.ReadingTheSelectedSide

/-! A stage handles the bit for one writing. When it is a bracket the
same stage settles the order of the two descriptions it contains. Prefer
the left quarter if both quarters work. -/
namespace ReasonProblem.Diagrams.Reflection
open MembershipSyntax Current
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

namespace Interval.Possibility
open Sign Space Line Formation CollectionRatioSyntax

open Quantity CollectionOrderSyntax

def leftOf : Sign → Sign
  | .tip => tip
  | .fork x _ => x

def rightOf : Sign → Sign
  | .tip => tip
  | .fork _ y => y

def Settles {s : Sign} (F : Axis s) (u : Sign) (d : Window) :=
  Uniform (position F (leftOf u)) (position F (rightOf u))
    (atSign F.positions d.lo) (atSign F.positions d.hi)

def Signals (p : Prop) (b : Bool) := b = true ↔ p

def Splits (r : Row) := ∀ u, r u ∨ ¬r u

variable {s : Sign} {F : Axis s} {d e : Window} {r : Row} {n : Count}
  {u : Sign} {b k : Bool}

theorem Signals.unique {p : Prop} (x : Signals p b) (y : Signals p k) : b = k := by
  cases b <;> cases k
  · rfl
  · exact (x.mpr (y.mp rfl))
  · exact (y.mpr (x.mp rfl)).symm
  rfl

theorem signal {p : Prop} (h : p ∨ ¬p) : ∃ b, Signals p b :=
  h.elim (fun t => ⟨true,fun _ => t,fun _ => rfl⟩)
    (fun t => ⟨false,fun h => False.elim (Bool.false_ne_true h),fun e => (t e).elim⟩)

def Move (F : Axis s) (r : Row) (n : Count) (d e : Window) :=
  ∃ u b k, u.label = n ∧ Signals (r u) b ∧ Signals (Settles F u (d.advance b true)) k ∧
    e = d.advance b k

theorem move (F : Axis s) (g : Splits r) (n : Count) (d : Window) :
    ∃ e, Move F r n d e := by
  obtain ⟨u,h⟩ := Sign.present n
  obtain ⟨b,t⟩ := signal (g u)
  have a : Settles F u (d.advance b true) ∨ ¬Settles F u (d.advance b true) :=
    uniformCases _ _ _ _
  obtain ⟨k,m⟩ := signal a
  exact ⟨_,u,b,k,h,t,m,rfl⟩

theorem Move.unique {a : Window} (h : Move F r n d e) (k : Move F r n d a) : e = a := by
  obtain ⟨i,b,x,p,q,l,rfl⟩ := h
  obtain ⟨j,c,y,t,v,m,rfl⟩ := k
  cases Sign.exact_label i j (p.trans t.symm)
  cases q.unique v
  cases l.unique m
  rfl

theorem Move.included (h : Move F r n d e) : Window.Part F d e := by
  obtain ⟨_,_,_,_,_,_,rfl⟩ := h
  exact Window.advancePart _ _ _ _

theorem Move.ready (h : Move F r n d e) (a : Window.Ready F d) : Window.Ready F e := by
  obtain ⟨_,_,_,_,_,_,rfl⟩ := h
  exact a.advance _ _

theorem Move.settled (h : Move F r u.label d e) : Settles F u e := by
  obtain ⟨j,b,k,g,_,m,rfl⟩ := h
  cases Sign.exact_label j u g
  cases k
  · exact (oneQuarter (linear F (leftOf u)) (linear F (rightOf u))
      (atSign F.positions (d.select b).lo) (atSign F.positions (d.select b).hi)).resolve_left
      (fun v => Bool.false_ne_true (m.mpr v))
  exact m.mp rfl

end Interval.Possibility

end ReasonProblem.Diagrams.Reflection
