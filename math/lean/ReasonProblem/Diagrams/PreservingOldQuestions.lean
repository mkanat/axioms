import ReasonProblem.Diagrams.CreationAndSupport

/-! A derivation of identity can be transferred as long as the contributors to one
side are present. Transfer at the intermediate description of a chain uses
preservation of contributors. -/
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
open Space
namespace Grammar

variable {s i j k x y z a b p q : Word}

def MovesTo (t s x y : Word) :=
  Same s x y ∧ (Supported t x → Same t x y)

variable [Cases]

theorem Same.travel (h : Same s x y) (k : Supported p x) : Same p x y := by
  have u : Triple (MovesTo p) :=
    fun n v w => (sameName n v w).and ((supported (.given p) v).imp (sameName (.given p) v w))
  refine (onSame u ?_ h).2 k
  have i := rules.2.2.2.1
  have e := rules.2.2.2.2.1
  refine ⟨?_,?_,?_,?_,?_,?_,?_⟩
  · exact fun l => ⟨i.1 _ _ l,fun g => i.1 _ _ (l.travel g)⟩
  · exact fun l => ⟨l.1.symm,fun g => (l.2 (l.1.symm.covers g)).symm⟩
  · exact fun l r => ⟨l.1.trans r.1,fun g => (l.2 g).trans (r.2 (l.1.covers g))⟩
  · exact fun l r => ⟨i.2.2.2 _ _ _ _ _ l.1 r.1,fun g => i.2.2.2 _ _ _ _ _ (l.2 g.left)
      (r.2 g.right)⟩
  · exact fun l r => ⟨e.1 _ _ _ l r,fun g => e.1 _ _ _ (l.travel g.left) (r.travel g.right)⟩
  · exact fun l r a b => ⟨e.2.1 _ _ _ _ _ l r a b,fun g => e.2.1 _ _ _ _ _
      (l.travel g.left.left) (r.travel g.left.right)
      (a.travel g.right.left) (b.travel g.right.right)⟩
  exact fun l => ⟨e.2.2 _ _ l,fun g => e.2.2 _ _ (l.travel g.left)⟩

end Grammar
end

/-! Adding individuals cannot collapse two old participants. All three witnesses to
Participation remain valid. -/
section
open Space (point bracket)
open Grammar Labels Positions Fraction
namespace Answers

variable {s i j k p q x y z u v : Word} {f r : Sign}

def Contains (t s : Word) := ∀ i, Listed s i → Listed t i

variable [Cases] {t : Word}

theorem Ask.travel (h : Ask s p x y) (e : Contains t s) : Ask t p x y := by
  obtain ⟨a,b,c,d,l,m,g⟩ := h
  have k {w : Word} (v : Form s w) : Form t w :=
    v.travel (fun i r => e i (v.covers i r))
  exact ⟨k a,k b,k c,fun u => d (u.travel a.covers),fun u => l (u.travel a.covers),
    fun u => m (u.travel b.covers),g⟩

theorem sameQuestion (a : Form s p) (b : Form s x) (c : Form s y)
    (l : Form t p) (m : Form t x) (n : Form t y) : Ask s p x y ↔ Ask t p x y := by
  have k {s t p x y : Word} (j : Form t p) (k : Form t x) (q : Form t y)
      (h : Ask s p x y) : Ask t p x y := by
    obtain ⟨a,b,_,d,l,m,g⟩ := h
    exact ⟨j,k,q,fun u => d (u.travel a.covers),fun u => l (u.travel a.covers),
      fun u => m (u.travel b.covers),g⟩
  exact ⟨k l m n,k a b c⟩

theorem sameAnswer (a : Form s p) (b : Form s x) (c : Form s y)
    (l : Form t p) (m : Form t x) (n : Form t y) (f : Sign) :
    Read s f p x y ↔ Read t f p x y :=
  and_congr (sameQuestion a b c l m n) Iff.rfl

end Answers
end

end Henkin.Drawing

end ReasonProblem.Diagrams.Reflection
