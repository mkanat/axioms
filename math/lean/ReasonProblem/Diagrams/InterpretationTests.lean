import ReasonProblem.Diagrams.TupleSlots

/-! An interpretation is actual syntax. It specifies the shape of each
description and the three formulas for validity, equality and membership, with
common parameters. -/
namespace ReasonProblem.Diagrams.Reflection
open MembershipSyntax Current
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

namespace Henkin
open Sign

structure Interpretation (I J A B : Type) where
  writings : Block I
  predicates : Block J
  domain : Sentence (I ⊕ A) (J ⊕ B)
  equal : Sentence (I ⊕ I ⊕ A) (J ⊕ J ⊕ B)
  member : Sentence (I ⊕ I ⊕ A) (J ⊕ J ⊕ B)

namespace Interpretation
variable {I J A B N V : Type} (F : Interpretation I J A B)

def domainAt (θ : Tuple A B N V) (x : Tuple I J N V) :=
  reletter (Sum.elim x.n θ.n) (Sum.elim x.p θ.p) F.domain

def relate (m : Sentence (I ⊕ I ⊕ A) (J ⊕ J ⊕ B)) (θ : Tuple A B N V)
    (x y : Tuple I J N V) :=
  reletter (Sum.elim x.n (Sum.elim y.n θ.n)) (Sum.elim x.p (Sum.elim y.p θ.p)) m

def In (η : Values A B) (a : Values I J) :=
  Means F.domain (Sum.elim a.n η.n) (Sum.elim a.p η.p)

def Rel (m : Sentence (I ⊕ I ⊕ A) (J ⊕ J ⊕ B)) (η : Values A B) (a b : Values I J) :=
  Means m (Sum.elim a.n (Sum.elim b.n η.n)) (Sum.elim a.p (Sum.elim b.p η.p))

abbrev Item (η : Values A B) := {a : Values I J // F.In η a}
def candidate (η : Values A B) : Candidate where
  D := F.Item η
  eq x y := Rel F.equal η x.val y.val
  mem x y := Rel F.member η x.val y.val

variable {η : Values A B} {θ : Tuple A B N V} {x y : Tuple I J N V}
  {a b : Values I J} {ρ : N → Word} {δ : V → Sign}

theorem domainTest (t : θ.reads ρ δ η) (u : x.reads ρ δ a) :
    Means (F.domainAt θ x) ρ δ ↔ F.In η a := by
  apply relettered
  · rintro (i|i)
    · exact u.1 i
    exact t.1 i
  rintro (j|j)
  · exact u.2 j
  exact t.2 j

theorem relationTest (m : Sentence (I ⊕ I ⊕ A) (J ⊕ J ⊕ B)) (t : θ.reads ρ δ η)
    (u : x.reads ρ δ a) (v : y.reads ρ δ b) :
    Means (relate m θ x y) ρ δ ↔ Rel m η a b := by
  apply relettered
  · rintro (i|i|i)
    · exact u.1 i
    · exact v.1 i
    exact t.1 i
  rintro (j|j|j)
  · exact u.2 j
  · exact v.2 j
  exact t.2 j

end Interpretation

end Henkin

end ReasonProblem.Diagrams.Reflection
