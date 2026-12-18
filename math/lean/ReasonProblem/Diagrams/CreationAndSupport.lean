import ReasonProblem.Diagrams.UniqueCodesInTheModel

/-! The same internal table numbers the individuals of every stock. A label
occurring in a stock has smaller code, so the stock itself is a fresh label. -/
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
open Size
namespace Index

variable [Cases] {x y z t i j a b c d : Word}

def Smaller (i x : Word) := ∃ b a, Complete i b ∧ Complete x a ∧ value b < value a

theorem smaller : Link Smaller := by
  intro C i x l m
  unfold Smaller
  apply Definable.someN Cases.em
  apply Definable.someN Cases.em
  have b := (Named.latest C).moreN
  have a := Named.latest C.moreN
  exact (complete l.moreN.moreN b).and ((complete m.moreN.moreN a).and
    ((namedValue b).lt (namedValue a)))

theorem Smaller.trans (l : Smaller i x) (r : Smaller x y) : Smaller i y := by
  obtain ⟨_,_,g,k,u⟩ := l
  obtain ⟨_,_,h,v,t⟩ := r
  have w := ((valueEqual k.1 h.1).mp (k.2.2.1 _ h.2.1)).le
  exact ⟨_,_,g,v,Lt.thenLe u (Le.chain w (Lt.le t))⟩

theorem bigger (x y : Word) : Smaller x (.pair x y) ∧ Smaller y (.pair x y) := by
  obtain ⟨a,l⟩ := encode x
  obtain ⟨b,r⟩ := encode y
  obtain ⟨c,v⟩ := (pairSize (value a) (value b)).repr
  have w : Combines a b c := ⟨l.1,r.1,v⟩
  exact ⟨⟨_,_,l,l.build r w,w.larger.1⟩,⟨_,_,r,l.build r w,w.larger.2⟩⟩

theorem listed (h : Grammar.Listed x i) : Smaller i x :=
  Grammar.onList (r := fun t y => Smaller y t) (fun l m => smaller m l)
    (fun _ _ => (bigger _ _).1) (fun _ _ _ _ k => k.trans (bigger _ _).2) h

theorem fresh (x : Word) : ¬Grammar.Listed x x := by
  intro h
  obtain ⟨_,_,l,r,u⟩ := listed h
  exact Lt.notLe u ((valueEqual r.1 l.1).mp (r.2.2.1 _ l.2.1)).le

theorem uniform : ∃ f, ∀ s, Labels.Numbering s f := by
  obtain ⟨f,k⟩ := records.table
  refine ⟨f,fun _ => ⟨?_,?_,?_⟩⟩
  · intro i _
    obtain ⟨_,h⟩ := encode i
    exact ⟨_,h.1,(k _ _).mpr h.2.1⟩
  · intro i m n l r
    obtain ⟨_,h⟩ := encode i
    exact (h.2.2.1 _ ((k _ _).mp l)).symm.trans (h.2.2.1 _ ((k _ _).mp r))
  intro i j m l r
  obtain ⟨_,h⟩ := encode i
  exact (h.matches ((k _ _).mp r)).mpr (h.2.2.1 _ ((k _ _).mp l))

end Index
end

/-! A formed description remains available in any stock containing every
contributor. The calculation works for a change of stock even when some other
individuals have been removed. -/
section
open Space
namespace Grammar

variable {s i j k x y z a b p q : Word}

def Supported (s x : Word) := ∀ i, Uses x i → Listed s i

theorem supported : Link Supported := by
  intro C s x n m
  unfold Supported
  apply Definable.allN
  exact (usesName m.moreN (.latest _)).imp (listName n.moreN (.latest _))

theorem Supported.left (h : Supported s (bracket x y)) : Supported s x :=
  fun i t => h i (t.left _)
theorem Supported.right (h : Supported s (bracket x y)) : Supported s y :=
  fun i t => h i (t.right _)
theorem Supported.both [Cases] (h : Supported s x) (k : Supported s y) : Supported s (bracket x y) :=
  fun i t => (atJoint.mp t).elim (h i) (k i)

variable [Cases]

theorem Form.covers (h : Form s x) : Supported s x := by
  refine onForm supported ?_ (fun _ _ _ _ _ l r => l.both r) h
  intro t i g k w
  exact (listName.shift (.self _) (atPoint w)).mp g

theorem Form.travel (h : Form s x) (k : Supported p x) : Form p x := by
  refine onForm (r := fun _ y => Supported p y → Form p y)
    (fun _ m => (supported (.given p) m).imp (formName (.given p) m)) ?_ ?_ h k
  · exact fun _ _ _ v => .single (v _ (.one _))
  exact fun _ _ _ _ _ u v g => (u g.left).joint (v g.right)

theorem Same.covers (h : Same s x y) (k : Supported p x) : Supported p y :=
  fun i t => k i ((h.preserves i).mpr t)

end Grammar
end

end Henkin.Drawing

end ReasonProblem.Diagrams.Reflection
