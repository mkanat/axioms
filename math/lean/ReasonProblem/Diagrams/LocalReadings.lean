import ReasonProblem.Diagrams.InternalAlphabet

/-! Local tables, with one predicate for their domain and one for their data.
Validity, the blank row and the bracket rule are tests on predicates alone. -/
namespace ReasonProblem.Diagrams.Reflection
open MembershipSyntax Current
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

namespace Henkin
open Sign

namespace Atlas
variable {H : Type} {B : Alphabet H} {W : H → Prop} (A : Atlas B W)

def AtRow (r : Sign) (x : Word) (a : H) := ∃ i, Slice r x i ∧ A.names i a
def RowTest (P : Sign → Prop) (r : Sign) (x : Word) := ∃ i, Slice r x i ∧ P i
def Link (r : Sign) (x y : Word) :=
  ∃ i j k, Slice r x i ∧ Slice r y j ∧ Slice r (.pair x y) k ∧ A.joined i j k

def Good (d r : Sign) :=
  (∀ x, Has d x → RowTest A.valid r x) ∧
  (Has d alphabet.blank → RowTest A.beginAt r alphabet.blank) ∧
  (∀ x y, Has d (.pair x y) → Has d x ∧ Has d y ∧ A.Link r x y)

def Rel (x : Word) (a : H) := ∃ d r, A.Good d r ∧ Has d x ∧ A.AtRow r x a

variable {A} {i d r t : Sign} {x y z : Word} {a b c : H}

theorem AtRow.read (h : A.AtRow r x a) (k : Slice r x i) : A.names i a :=
  let ⟨_,e,u⟩ := h
  A.respects (e.same k) u

theorem AtRow.moves (h : A.AtRow r x a) (k : SameRow r x t y) : A.AtRow t y a :=
  let ⟨_,e,u⟩ := h
  ⟨_,k.moves e,u⟩

theorem AtRow.respects (h : A.AtRow r x a) (e : Eqv x y) : A.AtRow r y a :=
  let ⟨_,g,u⟩ := h
  ⟨_,g.respects e,u⟩

theorem AtRow.only (h : A.AtRow r x a) (k : A.AtRow r x b) : A.eq a b :=
  let ⟨_,e,u⟩ := k
  A.only (h.read e) u

theorem AtRow.change (h : A.AtRow r x a) (k : A.eq a b) : A.AtRow r x b :=
  let ⟨_,e,u⟩ := h
  ⟨_,e,A.equivalent k u⟩

theorem row_iff : RowTest A.valid r x ↔ ∃ a, A.AtRow r x a :=
  ⟨fun ⟨i,e,a,u⟩ => ⟨a,i,e,u⟩,fun ⟨a,i,e,u⟩ => ⟨i,e,a,u⟩⟩

theorem link_iff (u : A.AtRow r x a) (v : A.AtRow r y b) :
    A.Link r x y ↔ A.AtRow r (.pair x y) (B.join a b) := by
  constructor
  · rintro ⟨i,j,k,e,f,g,l⟩
    exact ⟨k,g,(result (u.read e) (v.read f)).mp l⟩
  rintro ⟨k,g,l⟩
  obtain ⟨i,e,m⟩ := u
  obtain ⟨j,f,n⟩ := v
  exact ⟨i,j,k,e,f,g,a,b,m,n,l⟩

theorem Good.atValue (h : A.Good d r) (u : Has d x) : ∃ a, A.AtRow r x a :=
  row_iff.mp (h.1 x u)

theorem Good.begin (h : A.Good d r) (u : Has d alphabet.blank) :
    A.AtRow r alphabet.blank B.blank := h.2.1 u

theorem Good.subterms (h : A.Good d r) (u : Has d (.pair x y)) : Has d x ∧ Has d y :=
  ⟨(h.2.2 x y u).1,(h.2.2 x y u).2.1⟩

theorem Good.nextRow (h : A.Good d r) (u : Has d (.pair x y))
    (v : A.AtRow r x a) (w : A.AtRow r y b) : A.AtRow r (.pair x y) (B.join a b) :=
  (link_iff v w).mp (h.2.2 _ _ u).2.2

end Atlas

end Henkin

end ReasonProblem.Diagrams.Reflection
