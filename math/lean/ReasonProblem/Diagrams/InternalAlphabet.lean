import ReasonProblem.Diagrams.LetterTests

/-! A proposed alphabet inside the term model. Values need only be unique up to
an equivalence. A predicate names a value, and predicates with the same answers
are interchangeable. -/
namespace ReasonProblem.Diagrams.Reflection
open MembershipSyntax Current
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

namespace Henkin
open Sign

variable {H : Type} {B : Alphabet H} {W : H → Prop}
structure Atlas (B : Alphabet H) (W : H → Prop) where
  eq : H → H → Prop
  refl : ∀ x, eq x x
  symm : ∀ {x y}, eq x y → eq y x
  trans : ∀ {x y z}, eq x y → eq y z → eq x z
  join : ∀ {x y u v}, eq x u → eq y v → eq (B.join x y) (B.join u v)
  hit : ∀ {x y}, eq x y → (W x ↔ W y)
  names : Sign → H → Prop
  onto : ∀ x, ∃ i, names i x
  respects : ∀ {i j x}, Agree i j → names i x → names j x
  only : ∀ {i x y}, names i x → names i y → eq x y
  equivalent : ∀ {i x y}, eq x y → names i x → names i y

namespace Atlas
variable (A : Atlas B W)

def valid (i : Sign) := ∃ x, A.names i x
def matchName (i j : Sign) := ∃ x, A.names i x ∧ A.names j x
def beginAt (i : Sign) := A.names i B.blank
def joined (i j k : Sign) := ∃ x y, A.names i x ∧ A.names j y ∧ A.names k (B.join x y)
def marked (i : Sign) := ∃ x, A.names i x ∧ W x

structure Visible : Prop where
  valid : Express1 A.valid
  matchName : Express2 A.matchName
  beginAt : Express1 A.beginAt
  joined : Express3 A.joined
  marked : Express1 A.marked

variable {A} {i j k : Sign} {x y z : H}

theorem same (u : A.names i x) (v : A.names j y) : A.matchName i j ↔ A.eq x y := by
  refine ⟨?_,fun h => ⟨y,A.equivalent h u,v⟩⟩
  rintro ⟨t,a,b⟩
  exact A.trans (A.only u a) (A.only b v)

theorem result (u : A.names i x) (v : A.names j y) :
    A.joined i j k ↔ A.names k (B.join x y) := by
  refine ⟨?_,fun h => ⟨x,y,u,v,h⟩⟩
  rintro ⟨a,b,m,n,t⟩
  exact A.equivalent (A.join (A.only m u) (A.only n v)) t

theorem found (u : A.names i x) : A.marked i ↔ W x :=
  ⟨fun ⟨_,a,b⟩ => (A.hit (A.only a u)).mp b,fun w => ⟨x,u,w⟩⟩

end Atlas

end Henkin

end ReasonProblem.Diagrams.Reflection
