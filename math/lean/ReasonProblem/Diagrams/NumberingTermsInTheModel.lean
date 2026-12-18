import ReasonProblem.Diagrams.ReadingTheEightComparisonLaws

/-! A square marks the start of each block of codes. Adding the first component
identifies the point in the block. Reserve zero for the blank. -/
namespace ReasonProblem.Diagrams.Reflection
open MembershipSyntax Current
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

namespace Henkin.Drawing
open Sign
set_option linter.concreteInstances false

section
namespace Size
variable [Cases] {a b c d x y z : Size}

def pairSize (a b : Size) := ((a+b) * (a+b) + a).next

theorem blockOrder (h : a+b < c+d) : pairSize a b < pairSize c d := by
  let x := a+b
  let y := c+d
  have k : x*x + a ≤ x.next*x :=
    Le.chain (Le.add (refl _) (increase a b))
      ((swap _ _).trans (nextTimes x x).symm).le
  have v : zero < y := Lt.thenLe (afterZero x) h
  have t : x*x + a < y*y + c :=
    Le.thenLt (Le.chain k (Le.right h x))
      (Lt.thenLe (Lt.mul h v) (increase _ _))
  exact Le.next t

theorem pairUnique (e : Same (pairSize a b) (pairSize c d)) : Same a c ∧ Same b d := by
  rcases trichotomy (a+b) (c+d) with h|h|h
  · exact (Lt.notLe (blockOrder h) e.symm.le).elim
  · exact (Lt.notLe (blockOrder h) e.le).elim
  have k := leftCancel ((cancel e).trans ((h.times h).symm.plus (.refl _)))
  exact ⟨k,leftCancel (h.trans (k.symm.plus (.refl _)))⟩

theorem pairLarger (a b : Size) : a < pairSize a b ∧ b < pairSize a b := by
  let x := a + b
  have h : x ≤ x*x := by
    rcases split x with h|⟨u,h⟩
    · exact Le.chain h.le (first _)
    exact repeatLeft _ (Lt.thenLe (afterZero u) h.symm.le)
  have k : x < pairSize a b := Le.next (Le.chain h (increase _ _))
  exact ⟨Le.thenLt (increase _ _) k, Le.thenLt (Le.chain (increase _ _) (swap _ _).le) k⟩

theorem pairChange (h : Same a c) (k : Same b d) : Same (pairSize a b) (pairSize c d) :=
  (((h.plus k).times (h.plus k)).plus h).next

end Size
end

/-! Assign codes to all internal terms. The recursion rule uses only names of
internal numbers, and every admissible name for the result is allowed. -/
section
open Size
namespace Index

variable [Cases] {x y z t i j a b c d : Word}

def Combines (a b c : Word) :=
  Number a ∧ Number b ∧ (pairSize (value a) (value b)).atTerm c

def Rules (p : Word → Word → Prop) :=
  p blank blank ∧ ∀ x y a b c, p x a → p y b → Combines a b c → p (.pair x y) c

def Code (x a : Word) := ∀ g, Rules (Entry g) → Entry g x a

theorem combines : Triple Combines := by
  intro C a b c p q r
  have l := namedValue p
  have m := l.plus (namedValue q)
  exact (numberName p).and ((numberName q).and (((m.times m).plus l).next.atWord r))

theorem records : Link Code := by
  intro C x a p q
  unfold Code Rules
  apply Definable.allP
  have u := Letter.latest C
  apply Definable.imp _ (entryName u p.moreP q.moreP)
  apply (entryName u (.given _) (.given _)).and
  apply Definable.allN
  apply Definable.allN
  apply Definable.allN
  apply Definable.allN
  apply Definable.allN
  let D := C.moreP
  have l := (Named.latest D).moreN.moreN.moreN.moreN
  have r := (Named.latest D.moreN).moreN.moreN.moreN
  have i := (Named.latest D.moreN.moreN).moreN.moreN
  have j := (Named.latest D.moreN.moreN.moreN).moreN
  have k := Named.latest D.moreN.moreN.moreN.moreN
  have f := u.moreN.moreN.moreN.moreN.moreN
  exact (entryName f l i).imp ((entryName f r j).imp
    ((combines i j k).imp (entryName f (l.pair r) k)))

theorem zero : Code blank blank := fun _ h => h.1

theorem Code.build (l : Code x a) (r : Code y b) (k : Combines a b c) :
    Code (.pair x y) c :=
  fun f h => h.2 _ _ _ _ _ (l f h) (r f h) k

theorem least {p : Word → Word → Prop} (d : Link p) (k : Rules p) (h : Code x a) :
    p x a := by
  obtain ⟨r,t⟩ := d.table
  apply (t _ _).mp
  exact h r ⟨(t _ _).mpr k.1,fun u v i j l g w z =>
    (t _ _).mpr (k.2 u v i j l ((t _ _).mp g) ((t _ _).mp w) z)⟩

end Index
end

end Henkin.Drawing

end ReasonProblem.Diagrams.Reflection
