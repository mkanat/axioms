import ReasonProblem.Coding.Execution

/-! Each genuine execution is eventually registered on a finite
table. The schedule of rows is inherited from Rules.closure. -/
namespace ReasonProblem.Describe.Execution
open Current Arithmetic Quantity CollectionOrderSyntax Written Script
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

open Selection Simulate Derivation

theorem available (x y z i p q f : Count) :
    book.rules.closed ⟨x,y,z,i,p,q,f⟩ book.rules.Derived :=
  book.rules.closure Typing.all_rows _

namespace Appears
variable {x y z i p q f : Count}

theorem take (x : Count) : Appears (key Tag.take zero) x x :=
  ⟨(available x zero zero zero zero zero zero).1.1⟩

theorem base (x : Count) : Appears (key Tag.base zero) x zero :=
  ⟨(available x zero zero zero zero zero zero).1.2.1⟩

theorem skip (x : Count) : Appears (key Tag.skip zero) x zero :=
  ⟨(available x zero zero zero zero zero zero).1.2.2.1⟩

theorem left (x y : Count) : Appears (key Tag.left zero) (key x y) x :=
  ⟨(available x y zero zero zero zero zero).1.2.2.2.1⟩

theorem right (x y : Count) : Appears (key Tag.right zero) (key x y) y :=
  ⟨(available x y zero zero zero zero zero).1.2.2.2.2.1⟩

theorem keep (p x : Count) : Appears (key Tag.keep p) x (key p x) :=
  ⟨(available x zero zero zero p zero zero).1.2.2.2.2.2⟩

theorem step (e : Appears p x y) : Appears (key Tag.step p) x (next y) :=
  ⟨((available x y zero zero p zero zero).2.1 e.stored).1⟩

theorem first (e : Appears p x y) : Appears (key Tag.first p) x (front false y) :=
  ⟨((available x y zero zero p zero zero).2.1 e.stored).2.1⟩

theorem second (e : Appears p x y) : Appears (key Tag.second p) x (front true y) :=
  ⟨((available x y zero zero p zero zero).2.1 e.stored).2.2⟩

theorem thenDo (e : Appears p x y) (h : Appears q y z) :
    Appears (key Tag.thenDo (key p q)) x z :=
  ⟨(available x y z zero p q zero).2.2.1.1 e.stored h.stored⟩

theorem pair (e : Appears p x y) (h : Appears q x z) :
    Appears (key Tag.pair (key p q)) x (key y z) :=
  ⟨(available x y z zero p q zero).2.2.1.2.1 e.stored h.stored⟩

theorem fill (e : Appears p x (key f i)) (h : Appears q x z) (k : Appears f (key i z) y) :
    Appears (key Tag.fill (key p q)) x y :=
  ⟨(available x y z i p q f).2.2.1.2.2 e.stored h.stored k.stored⟩

theorem branchL (f : Count) (e : Appears p x (front false z)) (h : Appears q (key x z) y) :
    Appears (key Tag.branch (triple p q f)) x y :=
  ⟨(available x y z zero p q f).2.2.2.1.1 e.stored h.stored⟩

theorem branchR (q : Count) (e : Appears p x (front true z)) (h : Appears f (key x z) y) :
    Appears (key Tag.branch (triple p q f)) x y :=
  ⟨(available x y z zero p q f).2.2.2.1.2 e.stored h.stored⟩

theorem start (f : Count) (e : Appears p x zero) (h : Appears q x y) :
    Appears (key Tag.repeatOn (triple p q f)) x y :=
  ⟨(available x y zero zero p q f).2.2.2.2.1 e.stored h.stored⟩

set_option maxHeartbeats 1200000 in
theorem next_step (e : Appears p x (next i))
    (h : Appears (key Tag.repeatOn (triple (literal i) q f)) x z)
    (k : Appears f (triple x i z) y) : Appears (key Tag.repeatOn (triple p q f)) x y :=
  ⟨(available x y z i p q f).2.2.2.2.2 e.stored h.stored k.stored⟩

end Appears

theorem complete {s t : Kind} {p : Code s t} {x : Data s} {y : Data t} (d : Run p x y) :
    Appears (write p) (data x) (data y) := by
  induction d with
  | use => exact Appears.take _
  | base => exact Appears.base _
  | step _ h => exact h.step
  | skip => exact Appears.skip _
  | thenDo _ _ h k => exact h.thenDo k
  | pair _ _ h k => exact h.pair k
  | left => exact Appears.left _ _
  | right => exact Appears.right _ _
  | first _ h => exact h.first
  | second _ h => exact h.second
  | @branchL _ _ _ _ _ _ _ _ _ q _ _ h k => exact Appears.branchL (write q) h k
  | @branchR _ _ _ _ _ _ _ _ _ q _ _ h k => exact Appears.branchR (write q) h k
  | keep => exact Appears.keep _ _
  | fill _ _ _ h k g => exact Appears.fill h k g
  | @start _ _ _ _ _ _ f _ _ h k => exact Appears.start (write f) h k
  | @more s _ _ _ i z f _ _ _ _ _ h k g =>
    rw [write,write_literal] at k
    exact Appears.next_step h k g

theorem present (p : Code .num .num) (x : Count) : Appears (write p) x (eval p x) := by
  obtain ⟨v,r,m⟩ := execution p (.num x) x ⟨rfl⟩
  have e : v = .num (eval p x) := m.down
  exact complete (e ▸ r : Run p (.num x) (.num (eval p x)))

end ReasonProblem.Describe.Execution
