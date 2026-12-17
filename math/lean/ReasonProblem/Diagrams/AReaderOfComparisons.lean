import ReasonProblem.Diagrams.DistinguishingAllIndividuals

/-! Finite trees asking only strict comparisons. The depth condition
checks that both possible branches are legal and have the same length. -/
namespace ReasonProblem.Diagrams.Reflection
open MembershipSyntax Current
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

namespace Interval.Possibility
open Sign Space Line Formation CollectionRatioSyntax

inductive Tree where
  | out (b : Bool)
  | ask (p x y : Sign) (l r : Tree)

namespace Tree

def Gives (r : Row) (b : Bool) : Tree → Prop
  | .out a => a = b
  | .ask p x y l t => (Strict r p x y ∧ Gives r b l) ∨ (Strict r p y x ∧ Gives r b t)

inductive Legal (s : Sign) : Tree → Count → Prop where
  | out {b} : Legal s (.out b) zero
  | ask {p x y l h n} : Ask s p x y → Built s p → Built s x → Built s y →
      Legal s l n → Legal s h n → Legal s (.ask p x y l h) (next n)

variable {s : Sign} {F : Axis s} {r : Row} {d : Window} {i j b : Bool}

theorem unique (t : Tree) (a : t.Gives r i) (h : t.Gives r j) : i = j := by
  induction t with
  | out => exact Eq.trans (Eq.symm a) h
  | ask _ _ _ _ _ l m =>
    rcases a with ⟨p,q⟩|⟨p,q⟩ <;> rcases h with ⟨x,y⟩|⟨x,y⟩
    · exact l q y
    · exact (p.2 x.1).elim
    · exact (p.2 x.1).elim
    exact m q y

def test (F : Axis s) (d : Window) (t : Bool → Tree) :=
  ask F.A F.C d.mid (t true) (t false)

theorem permitted {t : Bool → Tree} {n : Count} (a : Window.Ready F d) (h : ∀ b, Legal s (t b) n) :
    Legal s (test F d t) (next n) :=
  .ask a.ask (fixedA F).legal (.single (listed_iff.mpr F.c.property))
    a.middle.legal (h true) (h false)

theorem follow {t : Bool → Tree} (a : Window.Reply F d r b) (h : Gives r i (t b)) :
    Gives r i (test F d t) := by
  cases b
  · exact .inr ⟨a,h⟩
  exact .inl ⟨a,h⟩

def read (F : Axis s) (n : Count) : Window → Tree :=
  Attach.iterate (fun d => test F d out)
    (fun t d => test F d (fun b => test F (d.select b) (fun k => t (d.advance b k)))) n

def cost (n : Count) := Attach.iterate (next zero) (fun m => next (next m)) n

theorem depth (F : Axis s) : ∀ n, ∀ d, Window.Ready F d → Legal s (read F n d) (cost n) := by
  apply Attach.every
  · exact fun _ a => permitted a (t := out) fun _ => .out
  intro n h d a
  exact permitted a (t := fun b => test F (d.select b) (fun k => read F n (d.advance b k)))
    fun b => permitted (a.select b) (t := fun k => read F n (d.advance b k))
      fun k => h _ (a.advance b k)

end Tree

end Interval.Possibility

end ReasonProblem.Diagrams.Reflection
